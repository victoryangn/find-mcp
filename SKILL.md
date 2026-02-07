---
name: find-mcp
description: Search, discover, and install MCP (Model Context Protocol) servers from official and community sources. Use when finding new MCP servers, browsing available servers by category, or installing MCP servers to extend Claude Code capabilities.
author: OpenClaw contributors
version: 1.1.0
---

# Find MCP Servers

Search, discover, and install MCP (Model Context Protocol) servers from official and community sources. This skill helps you extend Claude Code's capabilities by finding and installing MCP servers.

## Quick Start

### Search for servers

Search by keyword across server names, descriptions, and tags:

```bash
python {baseDir}/scripts/find_mcp.py search filesystem
python {baseDir}/scripts/find_mcp.py search database --category database
```

### Browse by category

List all servers or filter by category:

```bash
# List all servers grouped by category
python {baseDir}/scripts/find_mcp.py list

# List servers in a specific category
python {baseDir}/scripts/find_mcp.py list --category database

# List only installed servers
python {baseDir}/scripts/find_mcp.py list --installed
```

### Interactive selection

Use the interactive mode to browse and select servers:

```bash
python {baseDir}/scripts/find_mcp.py interactive
python {baseDir}/scripts/find_mcp.py interactive --category database
```

### Get server details

View detailed information about a specific server:

```bash
python {baseDir}/scripts/find_mcp.py info filesystem
```

### Install a server

Install an MCP server:

```bash
# Install directly
python {baseDir}/scripts/find_mcp.py install filesystem

# Dry run (show command without executing)
python {baseDir}/scripts/find_mcp.py install filesystem --dry-run
```

### Update catalog

Update the local server catalog:

```bash
python {baseDir}/scripts/find_mcp.py fetch
# or
python {baseDir}/scripts/fetch_catalog.py
```

## Core Commands

### `search <query> [--category CAT]`

Search for servers by keyword. The search looks at server names, descriptions, and tags.

```bash
python {baseDir}/scripts/find_mcp.py search postgres
python {baseDir}/scripts/find_mcp.py search "web scraping" --category web
```

### `list [--category CAT] [--installed]`

List servers with optional filtering.

```bash
# All servers
python {baseDir}/scripts/find_mcp.py list

# By category
python {baseDir}/scripts/find_mcp.py list --category database

# Only installed
python {baseDir}/scripts/find_mcp.py list --installed
```

### `categories`

List all available categories with server counts.

```bash
python {baseDir}/scripts/find_mcp.py categories
```

### `info <name>`

Show detailed information about a server including installation command.

```bash
python {baseDir}/scripts/find_mcp.py info filesystem
```

### `install <name> [--dry-run]`

Install an MCP server using the Claude CLI.

```bash
python {baseDir}/scripts/find_mcp.py install filesystem
python {baseDir}/scripts/find_mcp.py install filesystem --dry-run
```

### `interactive [--category CAT]`

Interactive server selection with number or name input.

```bash
python {baseDir}/scripts/find_mcp.py interactive
python {baseDir}/scripts/find_mcp.py interactive --category database
```

### `fetch`

Update the local server catalog from remote sources.

```bash
python {baseDir}/scripts/find_mcp.py fetch
```

### `help [--examples]`

Show help with optional detailed examples.

```bash
python {baseDir}/scripts/find_mcp.py help --examples
```

## Global Options

- `--fetch`: Update catalog before running the command
- `--category CAT`: Filter by category
- `--installed`: Show only installed servers
- `--dry-run`: Show command without executing

## Available Categories

Servers are organized into the following categories:

- **database**: SQL and NoSQL databases (postgres, mysql, sqlite, mongodb, redis, prisma)
- **file-access**: File system operations (filesystem, directory, storage)
- **web**: Web scraping, fetching, browser automation (http, fetch, puppeteer, playwright)
- **api**: External API integrations (github, slack, notion, google, openai, linear, jira)
- **productivity**: Note-taking, tasks, calendar, knowledge management (obsidian, memory)
- **media**: Image, video, audio processing (pdf, document)
- **development**: Development tools (git, docker, kubernetes, ci/cd, code, build, test)
- **ai**: AI model integrations (llm, model, embedding, vector, openai, anthropic, claude)
- **communication**: Messaging platforms (slack, discord, telegram, email)
- **data**: Data processing and transformation (csv, json, xml, etl)
- **general**: General purpose servers
- **official**: Official reference servers from modelcontextprotocol

## Integration with Claude MCP

This skill works with the native `claude mcp` command:

```bash
# List installed servers
claude mcp list

# Get server details
claude mcp get <name>

# Remove a server
claude mcp remove <name>
```

## Catalog Management

The server catalog is cached locally and automatically expires after 24 hours. Use `--fetch` to update manually:

```bash
# Update catalog before running command
python {baseDir}/scripts/find_mcp.py search --fetch filesystem

# Force catalog refresh
python {baseDir}/scripts/fetch_catalog.py --force
```

The catalog aggregates data from multiple sources:
- awesome-mcp-servers (community curated list)
- modelcontextprotocol/servers (official reference servers)

## Trigger Words

This skill activates when you say:

- "find mcp servers", "search mcp", "discover mcp"
- "install mcp server", "add mcp"
- "list mcp servers", "show mcp servers"
- "mcp for <category>", "mcp server for <use case>"
- "有什么 MCP 服务器", "找一个 MCP"

## Examples

```
User: "Find a database MCP server"
Response:
  Executing: python find_mcp.py list --category database
  Shows available database servers with descriptions

User: "Tell me about the filesystem MCP"
Response:
  Executing: python find_mcp.py info filesystem
  Shows detailed info including install command

User: "Install the SQLite MCP server"
Response:
  Executing: python find_mcp.py install sqlite
  Installs the server using claude mcp add

User: "Search for web scraping MCPs"
Response:
  Executing: python find_mcp.py search "web scraping"
  Shows matching servers
```

## Features

- **Multi-source aggregation**: Combines data from community and official sources
- **Smart categorization**: Automatically categorizes servers by functionality
- **Tag system**: Extracts and displays relevant tags (official, language, features)
- **Installation tracking**: Shows which servers are already installed
- **Color output**: ANSI colors for better readability (respects NO_COLOR)
- **Interactive mode**: Browse and select servers interactively
- **Dry-run support**: Preview commands before execution
- **Auto-refresh**: Smart caching with automatic expiry

## Directory Structure

```
find-mcp/
├── SKILL.md              # This file
├── scripts/
│   ├── fetch_catalog.py  # Catalog fetcher with multi-source support
│   └── find_mcp.py       # Main CLI with color output and interactive mode
└── references/
    └── mcp_catalog.json  # Cached server catalog
```

## Contributing

To contribute improvements to this skill:

1. **Add new data sources**: Edit `scripts/fetch_catalog.py` to add new sources to the `SOURCES` dict
2. **Improve categorization**: Update the `categories` dict in `categorize_server()`
3. **Enhance tags**: Add new tag patterns in `extract_tags()`
4. **Fix bugs**: Report issues or submit pull requests

When adding new categories or tags:
- Keep category names lowercase and hyphenated
- Use descriptive, user-friendly category names
- Add tags that help users discover relevant servers

## License

MIT License - See LICENSE file for details.
