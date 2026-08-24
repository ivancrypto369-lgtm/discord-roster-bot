import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from datetime import datetime
from typing import Optional
import aiohttp
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

class RosterCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.rosters_dir = 'rosters_data'
        self.ensure_directory()

    def ensure_directory(self):
        """Ensure the rosters data directory exists"""
        if not os.path.exists(self.rosters_dir):
            os.makedirs(self.rosters_dir)

    def get_roster_file(self, guild_id: int, roster_name: str) -> str:
        """Get the file path for a roster"""
        return os.path.join(self.rosters_dir, f'{guild_id}_{roster_name}.json')

    def load_roster(self, guild_id: int, roster_name: str) -> dict:
        """Load a roster from file"""
        file_path = self.get_roster_file(guild_id, roster_name)
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                return json.load(f)
        return {'name': roster_name, 'members': [], 'created': datetime.now().isoformat()}

    def save_roster(self, guild_id: int, roster_name: str, data: dict):
        """Save a roster to file"""
        file_path = self.get_roster_file(guild_id, roster_name)
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)

    @app_commands.command(name='roster_create', description='Create a new roster')
    async def create_roster(self, interaction: discord.Interaction, name: str):
        """Create a new roster"""
        roster = self.load_roster(interaction.guild.id, name)
        self.save_roster(interaction.guild.id, name, roster)
        await interaction.response.send_message(f'✅ Roster "{name}" created!', ephemeral=True)

    @app_commands.command(name='roster_add', description='Add a member to roster')
    async def add_member(self, interaction: discord.Interaction, roster_name: str, member: str, role: Optional[str] = None):
        """Add a member to a roster"""
        roster = self.load_roster(interaction.guild.id, roster_name)
        
        new_member = {
            'name': member,
            'role': role or 'Member',
            'joined': datetime.now().isoformat(),
            'avatar_url': None
        }
        
        roster['members'].append(new_member)
        self.save_roster(interaction.guild.id, roster_name, roster)
        
        embed = discord.Embed(title='✅ Member Added', color=discord.Color.green())
        embed.add_field(name='Roster', value=roster_name, inline=False)
        embed.add_field(name='Member', value=member, inline=False)
        embed.add_field(name='Role', value=role or 'Member', inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name='roster_remove', description='Remove a member from roster')
    async def remove_member(self, interaction: discord.Interaction, roster_name: str, member: str):
        """Remove a member from a roster"""
        roster = self.load_roster(interaction.guild.id, roster_name)
        
        original_count = len(roster['members'])
        roster['members'] = [m for m in roster['members'] if m['name'].lower() != member.lower()]
        
        if len(roster['members']) == original_count:
            await interaction.response.send_message(f'❌ Member "{member}" not found in roster', ephemeral=True)
            return
        
        self.save_roster(interaction.guild.id, roster_name, roster)
        await interaction.response.send_message(f'✅ Member "{member}" removed from roster', ephemeral=True)

    @app_commands.command(name='roster_edit', description='Edit a member in roster')
    async def edit_member(self, interaction: discord.Interaction, roster_name: str, member: str, new_name: Optional[str] = None, new_role: Optional[str] = None):
        """Edit a member in a roster"""
        roster = self.load_roster(interaction.guild.id, roster_name)
        
        member_found = False
        for m in roster['members']:
            if m['name'].lower() == member.lower():
                if new_name:
                    m['name'] = new_name
                if new_role:
                    m['role'] = new_role
                m['updated'] = datetime.now().isoformat()
                member_found = True
                break
        
        if not member_found:
            await interaction.response.send_message(f'❌ Member "{member}" not found', ephemeral=True)
            return
        
        self.save_roster(interaction.guild.id, roster_name, roster)
        
        embed = discord.Embed(title='✅ Member Updated', color=discord.Color.blue())
        embed.add_field(name='Roster', value=roster_name, inline=False)
        if new_name:
            embed.add_field(name='New Name', value=new_name, inline=False)
        if new_role:
            embed.add_field(name='New Role', value=new_role, inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name='roster_view', description='View roster members')
    async def view_roster(self, interaction: discord.Interaction, roster_name: str):
        """View all members in a roster"""
        roster = self.load_roster(interaction.guild.id, roster_name)
        
        if not roster['members']:
            await interaction.response.send_message(f'❌ Roster "{roster_name}" is empty', ephemeral=True)
            return
        
        embed = discord.Embed(title=f'📋 {roster_name}', color=discord.Color.purple())
        
        for i, member in enumerate(roster['members'], 1):
            embed.add_field(
                name=f"{i}. {member['name']}",
                value=f"Role: {member['role']}",
                inline=False
            )
        
        embed.set_footer(text=f'Total members: {len(roster["members"])}')
        
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name='roster_addphoto', description='Add a photo to a member')
    async def add_photo(self, interaction: discord.Interaction, roster_name: str, member: str):
        """Add a photo to a roster member (attach image)"""
        await interaction.response.defer(ephemeral=True)
        
        # Check if there's an attachment
        if not interaction.message or not interaction.message.attachments:
            await interaction.followup.send('❌ Please attach an image', ephemeral=True)
            return
        
        attachment = interaction.message.attachments[0]
        
        if not attachment.content_type.startswith('image/'):
            await interaction.followup.send('❌ Please attach an image file', ephemeral=True)
            return
        
        roster = self.load_roster(interaction.guild.id, roster_name)
        
        member_found = False
        for m in roster['members']:
            if m['name'].lower() == member.lower():
                m['avatar_url'] = attachment.url
                member_found = True
                break
        
        if not member_found:
            await interaction.followup.send(f'❌ Member "{member}" not found', ephemeral=True)
            return
        
        self.save_roster(interaction.guild.id, roster_name, roster)
        await interaction.followup.send(f'✅ Photo added for {member}', ephemeral=True)

    @app_commands.command(name='roster_image', description='Generate a roster image')
    async def generate_roster_image(self, interaction: discord.Interaction, roster_name: str):
        """Generate a visual image of the roster"""
        await interaction.response.defer()
        
        roster = self.load_roster(interaction.guild.id, roster_name)
        
        if not roster['members']:
            await interaction.followup.send('❌ Roster is empty')
            return
        
        try:
            image = await self.create_roster_image(roster)
            await interaction.followup.send(file=discord.File(image, filename=f'{roster_name}_roster.png'))
        except Exception as e:
            await interaction.followup.send(f'❌ Error generating image: {str(e)}')

    async def create_roster_image(self, roster: dict) -> BytesIO:
        """Create a visual roster image"""
        # Create a new image
        width, height = 800, 100 + (len(roster['members']) * 120)
        image = Image.new('RGB', (width, height), color=(36, 37, 38))
        draw = ImageDraw.Draw(image)
        
        # Try to use a default font, fallback if not available
        try:
            title_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 36)
            member_font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 24)
        except:
            title_font = ImageFont.load_default()
            member_font = ImageFont.load_default()
        
        # Draw title
        draw.text((20, 20), f'📋 {roster["name"]}', fill=(255, 255, 255), font=title_font)
        
        # Draw members
        y_offset = 100
        for i, member in enumerate(roster['members']):
            # Draw member box
            box_coords = [(10, y_offset - 10), (width - 10, y_offset + 100)]
            draw.rectangle(box_coords, outline=(100, 100, 100), width=2)
            
            # Draw member info
            draw.text((30, y_offset + 10), f"{i + 1}. {member['name']}", fill=(255, 255, 255), font=member_font)
            draw.text((30, y_offset + 50), f"Role: {member['role']}", fill=(180, 180, 180), font=member_font)
            
            y_offset += 120
        
        # Save to bytes
        img_bytes = BytesIO()
        image.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        return img_bytes

async def setup(bot):
    await bot.add_cog(RosterCog(bot))
