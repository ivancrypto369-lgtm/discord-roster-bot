import discord
from discord.ext import commands
from discord import app_commands
import os
import json

class AdminCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.rosters_dir = 'rosters_data'

    @app_commands.command(name='roster_list', description='List all rosters')
    @app_commands.checks.has_permissions(administrator=True)
    async def list_rosters(self, interaction: discord.Interaction):
        """List all rosters in this server"""
        guild_id = interaction.guild.id
        rosters = []
        
        for filename in os.listdir(self.rosters_dir):
            if filename.startswith(str(guild_id)) and filename.endswith('.json'):
                roster_name = filename.replace(f'{guild_id}_', '').replace('.json', '')
                rosters.append(roster_name)
        
        if not rosters:
            await interaction.response.send_message('❌ No rosters found', ephemeral=True)
            return
        
        embed = discord.Embed(title='📚 Rosters', color=discord.Color.gold())
        embed.description = '\n'.join([f'• {r}' for r in rosters])
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name='roster_delete', description='Delete a roster')
    @app_commands.checks.has_permissions(administrator=True)
    async def delete_roster(self, interaction: discord.Interaction, roster_name: str):
        """Delete a roster"""
        file_path = os.path.join(self.rosters_dir, f'{interaction.guild.id}_{roster_name}.json')
        
        if not os.path.exists(file_path):
            await interaction.response.send_message(f'❌ Roster "{roster_name}" not found', ephemeral=True)
            return
        
        os.remove(file_path)
        await interaction.response.send_message(f'✅ Roster "{roster_name}" deleted', ephemeral=True)

    @app_commands.command(name='roster_export', description='Export roster as JSON')
    @app_commands.checks.has_permissions(administrator=True)
    async def export_roster(self, interaction: discord.Interaction, roster_name: str):
        """Export a roster as a JSON file"""
        file_path = os.path.join(self.rosters_dir, f'{interaction.guild.id}_{roster_name}.json')
        
        if not os.path.exists(file_path):
            await interaction.response.send_message(f'❌ Roster "{roster_name}" not found', ephemeral=True)
            return
        
        await interaction.response.send_message(file=discord.File(file_path, filename=f'{roster_name}.json'), ephemeral=True)

async def setup(bot):
    await bot.add_cog(AdminCog(bot))
