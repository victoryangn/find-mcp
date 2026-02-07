# Find MCP Servers

A command-line tool for searching, discovering, and installing MCP (Model Context Protocol) servers from official and community sources.

## Features

- **Multi-source aggregation**: Combines data from awesome-mcp-servers and modelcontextprotocol/servers
- **Smart categorization**: Automatically categorizes servers by functionality
- **Tag system**: Extracts and displays relevant tags (official, language, features)
- **Installation tracking**: Shows which servers are already installed
- **Color output**: ANSI colors for better readability (respects NO_COLOR)
- **Interactive mode**: Browse and select servers interactively
- **Dry-run support**: Preview commands before execution
- **Auto-refresh**: Smart caching with automatic expiry

## Installation

This is part of the OpenClaw project. The skill is located at:
```
openclaw/skills/find-mcp/
```

## Quick Start

### Search for servers
```bash
python scripts/find_mcp.py search filesystem
```

### List all servers
```bash
python scripts/find_mcp.py list
```

### List by category
```bash
python scripts/find_mcp.py list --category database
```

### Interactive selection
```bash
python scripts/find_mcp.py interactive
```

### Get server details
```bash
python scripts/find_mcp.py info filesystem
```

### Install a server
```bash
python scripts/find_mcp.py install filesystem
```

### Update catalog
```bash
python scripts/fetch_catalog.py
```

## Commands

| Command | Description |
|---------|-------------|
| `search <query>` | Search by keyword |
| `list [--category CAT] [--installed]` | List servers |
| `categories` | List all categories |
| `info <name>` | Show server details |
| `install <name> [--dry-run]` | Install a server |
| `interactive [--category CAT]` | Interactive selection |
| `fetch` | Update catalog |
| `help [--examples]` | Show help |

## Categories

- **database**: SQL and NoSQL databases
- **file-access**: File system operations
- **web**: Web scraping and automation
- **api**: External API integrations
- **productivity**: Notes, tasks, calendar
- **media**: Image, video, audio processing
- **development**: Development tools
- **ai**: AI model integrations
- **communication**: Messaging platforms
- **data**: Data processing
- **general**: General purpose

## Integration with Claude MCP

Works with the native `claude mcp` command:

```bash
# List installed servers
claude mcp list

# Get server details
claude mcp get <name>

# Remove a server
claude mcp remove <name>
```

## Directory Structure

```
find-mcp/
├── SKILL.md              # Skill metadata and documentation
├── README.md             # This file
├── LICENSE               # MIT License
├── .gitignore            # Git ignore rules
├── scripts/
│   ├── fetch_catalog.py  # Catalog fetcher
│   └── find_mcp.py       # Main CLI
└── references/
    └── mcp_catalog.json  # Cached catalog (auto-generated)
```

## Requirements

- Python 3.7+
- curl (for fetching catalog)
- claude CLI (for installing servers)

## Contributing

See SKILL.md for contribution guidelines.

## License

MIT License - See LICENSE file for details.
