# Discord Roster Bot

A feature-rich Discord bot for managing team rosters with image support and editing capabilities.

## Features

✨ **Core Features:**
- Create and manage multiple rosters
- Add, remove, and edit roster members
- Assign roles to members
- Attach photos/avatars to members
- Generate visual roster images
- Export rosters as JSON
- Easy-to-use slash commands

## Installation

### Prerequisites
- Python 3.10+
- A Discord bot token

### Setup

1. Clone this repository:
```bash
git clone https://github.com/ivancrypto369-lgtm/discord-roster-bot.git
cd discord-roster-bot
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the root directory:
```
DISCORD_TOKEN=your_discord_bot_token_here
```

4. Run the bot:
```bash
python bot.py
```

## Commands

### Roster Management

#### `/roster_create <name>`
Create a new roster.

**Example:**
```
/roster_create name: Team Alpha
```

#### `/roster_add <roster_name> <member> [role]`
Add a member to a roster with an optional role.

**Example:**
```
/roster_add roster_name: Team Alpha member: Alice role: Captain
```

#### `/roster_remove <roster_name> <member>`
Remove a member from a roster.

**Example:**
```
/roster_remove roster_name: Team Alpha member: Bob
```

#### `/roster_edit <roster_name> <member> [new_name] [new_role]`
Edit a member's information.

**Example:**
```
/roster_edit roster_name: Team Alpha member: Alice new_role: Vice Captain
```

#### `/roster_view <roster_name>`
View all members in a roster.

**Example:**
```
/roster_view roster_name: Team Alpha
```

#### `/roster_addphoto <roster_name> <member>`
Add or update a photo for a member (attach image when using command).

**Example:**
```
/roster_addphoto roster_name: Team Alpha member: Alice
(attach image)
```

#### `/roster_image <roster_name>`
Generate and display a visual image of the entire roster.

**Example:**
```
/roster_image roster_name: Team Alpha
```

### Admin Commands

#### `/roster_list`
List all rosters in the server (Admin only).

#### `/roster_delete <roster_name>`
Delete a roster (Admin only).

#### `/roster_export <roster_name>`
Export a roster as a JSON file (Admin only).

## Data Storage

Roster data is stored in JSON format in the `rosters_data/` directory. Each roster is stored as a separate file with the naming convention:

```
{guild_id}_{roster_name}.json
```

## File Structure

```
rosters_data/
├── 123456789_Team_Alpha.json
├── 123456789_Team_Beta.json
└── ...
```

## Example Roster JSON

```json
{
  "name": "Team Alpha",
  "members": [
    {
      "name": "Alice",
      "role": "Captain",
      "joined": "2024-01-15T10:30:00",
      "avatar_url": "https://cdn.discordapp.com/...",
      "updated": "2024-01-16T15:45:00"
    },
    {
      "name": "Bob",
      "role": "Member",
      "joined": "2024-01-15T10:35:00",
      "avatar_url": null
    }
  ],
  "created": "2024-01-15T10:25:00"
}
```

## Permissions

- **Roster Management Commands**: Available to all users
- **Admin Commands** (`roster_list`, `roster_delete`, `roster_export`): Require Administrator permission

## Troubleshooting

### Bot doesn't respond
- Ensure your bot token is correct in `.env`
- Check that the bot has the necessary permissions in your Discord server
- Ensure the bot is online

### Commands not appearing
- Invite the bot with the `applications.commands` scope
- Restart the bot after inviting

### Image generation fails
- Ensure Pillow is installed: `pip install Pillow`
- Check that you have proper font files available on your system

## License

MIT License - See LICENSE file for details

## Support

For issues and questions, please open an issue on GitHub.

## Contributing

Contributions are welcome! Please feel free to submit pull requests.
