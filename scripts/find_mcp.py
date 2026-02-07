#!/usr/bin/env python3
"""
Find MCP servers - search, list, and get info about available MCP servers.

This script provides an interactive interface for discovering and installing
MCP (Model Context Protocol) servers from the local catalog.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional


# Constants
CATALOG_PATH = Path(__file__).parent.parent / "references" / "mcp_catalog.json"
MCP_CONFIG_PATH = Path.home() / ".claude" / "mcp.json"

# Terminal settings
TERM_WIDTH = 80  # Default terminal width


class Colors:
    """ANSI color codes for terminal output."""

    # Color codes
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'

    # Status indicators
    CHECK = "✓"
    CROSS = "✗"
    ARROW = "→"
    BULLET = "•"
    INFO = "i"

    @classmethod
    def success(cls, msg: str) -> str:
        """Format a success message."""
        return f"{cls.OKGREEN}{msg}{cls.ENDC}"

    @classmethod
    def error(cls, msg: str) -> str:
        """Format an error message."""
        return f"{cls.FAIL}{msg}{cls.ENDC}"

    @classmethod
    def warning(cls, msg: str) -> str:
        """Format a warning message."""
        return f"{cls.WARNING}{msg}{cls.ENDC}"

    @classmethod
    def info(cls, msg: str) -> str:
        """Format an info message."""
        return f"{cls.OKCYAN}{msg}{cls.ENDC}"

    @classmethod
    def header(cls, msg: str) -> str:
        """Format a header message."""
        return f"{cls.HEADER}{msg}{cls.ENDC}"

    @classmethod
    def bold(cls, msg: str) -> str:
        """Format bold text."""
        return f"{cls.BOLD}{msg}{cls.ENDC}"

    @classmethod
    def dim(cls, msg: str) -> str:
        """Format dimmed text."""
        return f"{cls.DIM}{msg}{cls.ENDC}"

    @classmethod
    def success_mark(cls) -> str:
        """Get a success mark with color."""
        return f"{cls.OKGREEN}{cls.CHECK}{cls.ENDC}"

    @classmethod
    def error_mark(cls) -> str:
        """Get an error mark with color."""
        return f"{cls.FAIL}{cls.CROSS}{cls.ENDC}"

    @classmethod
    def info_mark(cls) -> str:
        """Get an info mark with color."""
        return f"{cls.OKCYAN}{cls.INFO}{cls.ENDC}"

    @classmethod
    def disable_colors(cls) -> None:
        """Disable all colors (for non-terminal output)."""
        cls.HEADER = ''
        cls.OKBLUE = ''
        cls.OKCYAN = ''
        cls.OKGREEN = ''
        cls.WARNING = ''
        cls.FAIL = ''
        cls.ENDC = ''
        cls.BOLD = ''
        cls.DIM = ''
        cls.UNDERLINE = ''


def init_colors() -> None:
    """Initialize colors based on terminal support."""
    # Disable colors if output is redirected or NO_COLOR is set
    if not sys.stdout.isatty() or os.environ.get('NO_COLOR'):
        Colors.disable_colors()


def print_header(title: str) -> None:
    """Print a section header."""
    print()
    print(Colors.bold(f"─── {title} " + "─" * max(0, TERM_WIDTH - len(title) - 6)))


def print_separator() -> None:
    """Print a separator line."""
    print(Colors.dim("─" * TERM_WIDTH))


def load_catalog() -> Dict:
    """
    Load the MCP server catalog.

    Returns:
        Catalog dictionary

    Exits:
        If catalog file is not found or invalid
    """
    if not CATALOG_PATH.exists():
        print(f"{Colors.error_mark()} Catalog not found")
        print(f"  Run: {Colors.info('python')} {Path(__file__).parent}/fetch_catalog.py")
        print(f"  Or use: {Colors.info('--fetch')} flag to update now")
        sys.exit(1)

    try:
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"{Colors.error_mark()} Failed to parse catalog: {e}")
        print(f"  Run: {Colors.info('python')} {Path(__file__).parent}/fetch_catalog.py --force")
        sys.exit(1)


def load_installed() -> Dict:
    """
    Load installed MCP servers from Claude config.

    Returns:
        Dictionary of installed servers
    """
    if MCP_CONFIG_PATH.exists():
        try:
            with open(MCP_CONFIG_PATH, "r") as f:
                return json.load(f).get("mcpServers", {})
        except (json.JSONDecodeError, IOError):
            pass
    return {}


def fetch_catalog() -> int:
    """
    Fetch the latest catalog by running fetch_catalog.py.

    Returns:
        Exit code from the fetch script
    """
    fetch_script = Path(__file__).parent / "fetch_catalog.py"

    if not fetch_script.exists():
        print(f"{Colors.error_mark()} Fetch script not found: {fetch_script}")
        return 1

    print(f"{Colors.info_mark()} Fetching latest catalog...")
    print()

    result = subprocess.run(
        [sys.executable, str(fetch_script)],
        cwd=fetch_script.parent
    )

    return result.returncode


def search(query: str, category: Optional[str] = None) -> None:
    """
    Search for servers by keyword.

    Args:
        query: Search query string
        category: Optional category filter
    """
    catalog = load_catalog()
    installed = load_installed()
    query_lower = query.lower()

    # Search across name, description, and tags
    results = [
        {**s, "installed": s["name"].lower() in [k.lower() for k in installed.keys()]}
        for s in catalog["servers"]
        if query_lower in s["name"].lower() or
           query_lower in s["description"].lower() or
           any(query_lower in tag.lower() for tag in s.get("tags", []))
    ]

    # Filter by category if specified
    if category:
        results = [s for s in results if s["category"] == category]

    print_header(f"Search Results: '{query}'")

    if not results:
        print(f"\n{Colors.info_mark()} No results found")
        print(f"  Try a different search term or use {Colors.info('list')} to browse all")
        return

    print(f"\n  Found {Colors.bold(str(len(results)))} server(s)\n")

    for i, server in enumerate(results, 1):
        print_server(server, index=i)
        print()


def list_servers(category: Optional[str] = None, show_installed: bool = False) -> None:
    """
    List all servers, optionally filtered by category.

    Args:
        category: Optional category filter
        show_installed: Only show installed servers
    """
    catalog = load_catalog()
    installed = load_installed()

    servers = catalog["servers"]

    # Mark installed servers
    servers = [
        {**s, "installed": s["name"].lower() in [k.lower() for k in installed.keys()]}
        for s in servers
    ]

    # Apply filters
    if category:
        servers = [s for s in servers if s["category"] == category]
        title = f"Category: {category}"
    elif show_installed:
        servers = [s for s in servers if s["installed"]]
        title = "Installed Servers"
    else:
        title = "All Servers"

    if not servers:
        print(f"\n{Colors.info_mark()} No servers found")
        if show_installed:
            print(f"  No MCP servers are currently installed")
            print(f"  Use {Colors.info('install <name>')} to add a server")
        return

    print_header(title)
    print(f"\n  Total: {Colors.bold(str(len(servers)))} server(s)\n")

    # Group by category
    by_category = {}
    for server in servers:
        cat = server["category"]
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(server)

    for cat in sorted(by_category.keys()):
        cat_servers = by_category[cat]

        # Skip category if not the selected one
        if category and cat != category:
            continue

        # Category header
        cat_count = len(cat_servers)
        installed_count = sum(1 for s in cat_servers if s["installed"])
        status = f"{Colors.success_mark()} {installed_count}" if installed_count else f"{Colors.dim(str(0))}"
        print(f"\n  {Colors.header(cat)} {Colors.dim(f'({cat_count} total, {installed_count} installed)')}")

        for server in cat_servers:
            status = Colors.success_mark() if server["installed"] else Colors.dim("○")
            name = Colors.bold(server["name"]) if server["installed"] else server["name"]
            print(f"    {status} {name}")

    print()


def info(name: str, show_install: bool = False) -> None:
    """
    Show detailed info about a server.

    Args:
        name: Server name
        show_install: Show installation command
    """
    catalog = load_catalog()
    installed = load_installed()

    # Find server (case-insensitive)
    server = next(
        (s for s in catalog["servers"] if s["name"].lower() == name.lower()),
        None
    )

    if not server:
        print(f"\n{Colors.error_mark()} Server '{name}' not found")
        print(f"  Use {Colors.info('search')} or {Colors.info('list')} to find servers")
        return

    is_installed = name.lower() in [k.lower() for k in installed.keys()]

    # Print detailed info
    print_header(server["name"])
    print()

    # Description
    print(f"  {server['description']}")
    print()

    # Metadata
    print(f"  Category:    {Colors.header(server['category'])}")

    # Status
    if is_installed:
        print(f"  Status:      {Colors.success('Installed')}")
    else:
        print(f"  Status:      {Colors.dim('Not installed')}")

    # Repository
    print(f"  Repository:  {server['repository']}")

    # Source
    source = server.get("source", "unknown")
    print(f"  Source:      {Colors.info(source)}")

    # Tags
    tags = server.get("tags", [])
    if tags:
        tag_list = ", ".join(Colors.info(tag) for tag in tags)
        print(f"  Tags:        {tag_list}")

    # Install command
    if show_install and not is_installed:
        install = server.get("install", {})
        cmd = install.get("command", "")
        args = " ".join(install.get("args", []))

        print()
        print(f"  {Colors.header('Install command:')}")
        print(f"    {Colors.info('claude')} mcp add {server['name']} {Colors.dim('--')} {cmd} {args}")


def print_server(server: Dict, index: Optional[int] = None) -> None:
    """
    Print a formatted server summary.

    Args:
        server: Server dictionary with 'installed' flag
        index: Optional index number for listing
    """
    prefix = f"{index:2}. " if index else ""

    # Status indicator
    status = Colors.success_mark() if server.get("installed") else Colors.dim("○")

    # Name
    name_style = Colors.bold if server.get("installed") else lambda x: x
    name = name_style(server["name"])

    # Category badge
    category = Colors.dim(f"[{server['category']}]")

    # Description
    description = server["description"]

    print(f"  {prefix}{status} {name} {category}")
    print(f"     {Colors.dim(description)}")


def install(name: str, dry_run: bool = False) -> None:
    """
    Install an MCP server using claude mcp command.

    Args:
        name: Server name
        dry_run: Show command without executing
    """
    catalog = load_catalog()

    # Find server
    server = next(
        (s for s in catalog["servers"] if s["name"].lower() == name.lower()),
        None
    )

    if not server:
        print(f"\n{Colors.error_mark()} Server '{name}' not found")
        print(f"  Use {Colors.info('search')} or {Colors.info('list')} to find servers")
        sys.exit(1)

    print_header(f"Installing {server['name']}")
    print()

    # Show server info
    print(f"  {server['description']}")
    print(f"  Source: {Colors.info(server.get('source', 'unknown'))}")
    print()

    # Build claude mcp add command
    install_info = server.get("install", {})
    cmd = install_info.get("command", "")
    args = install_info.get("args", [])

    claude_cmd = ["claude", "mcp", "add", name, "--"]
    if cmd:
        claude_cmd.append(cmd)
    claude_cmd.extend(args)

    # Show command
    print(f"  {Colors.header('Command:')}")
    print(f"    {Colors.info(' '.join(claude_cmd))}")

    if dry_run:
        print()
        print(f"  {Colors.info_mark()} Dry run mode - command not executed")
        return

    print()
    print(f"  {Colors.info_mark()} Executing...")

    # Execute
    try:
        result = subprocess.run(claude_cmd, check=False)

        if result.returncode == 0:
            print()
            print(f"  {Colors.success_mark()} Successfully installed {Colors.bold(name)}")
            print()
            print(f"  Verify with: {Colors.info('claude mcp list')}")
            print(f"  Or use: {Colors.info('python')} {__file__} list --installed")
        else:
            print()
            print(f"  {Colors.error_mark()} Installation failed with exit code {result.returncode}")
            print(f"  Check the error messages above for details")
            sys.exit(1)

    except FileNotFoundError:
        print()
        print(f"  {Colors.error_mark()} 'claude' command not found")
        print(f"  Make sure Claude Code CLI is installed")
        sys.exit(1)


def interactive_select(category: Optional[str] = None) -> None:
    """
    Interactive server selection interface.

    Args:
        category: Optional category filter
    """
    catalog = load_catalog()

    servers = catalog["servers"]
    if category:
        servers = [s for s in servers if s["category"] == category]

    if not servers:
        print(f"\n{Colors.info_mark()} No servers available")
        return

    print_header("Interactive Selection")
    print(f"\n  Select a server to view details or install\n")

    # Group by category
    by_category = {}
    for server in servers:
        cat = server["category"]
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(server)

    # Display options
    options = []
    for cat in sorted(by_category.keys()):
        cat_servers = by_category[cat]
        for server in cat_servers:
            options.append(server)

    for i, server in enumerate(options, 1):
        print_server(server, index=i)

    print()
    print(f"  {Colors.dim('Enter server number or name (or q to quit)')}", end=" ")

    try:
        choice = input().strip()

        if choice.lower() in ('q', 'quit', 'exit'):
            print(f"\n  {Colors.info_mark()} Exiting")
            return

        # Parse choice
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(options):
                selected = options[idx]
            else:
                print(f"\n  {Colors.error_mark()} Invalid selection")
                return
        else:
            # Search by name
            selected = next(
                (s for s in options if s["name"].lower() == choice.lower()),
                None
            )
            if not selected:
                print(f"\n  {Colors.error_mark()} Server not found")
                return

        # Show details and prompt for action
        print()
        info(selected["name"], show_install=True)
        print()

        print(f"  {Colors.header('Actions:')}")
        print(f"    1. Install this server")
        print(f"    2. View repository")
        print(f"    3. Go back")
        print()
        print(f"  {Colors.dim('Enter choice')}", end=" ")

        action = input().strip()

        if action == "1":
            print()
            install(selected["name"])
        elif action == "2":
            import webbrowser
            print()
            print(f"  {Colors.info_mark()} Opening repository...")
            webbrowser.open(selected["repository"])
        elif action in ("3", "q", "quit"):
            print()
            print(f"  {Colors.info_mark()} Exiting")
        else:
            print()
            print(f"  {Colors.info_mark()} Invalid choice")

    except (EOFError, KeyboardInterrupt):
        print()
        print(f"\n  {Colors.info_mark()} Cancelled")


def list_categories() -> None:
    """List all available categories with server counts."""
    catalog = load_catalog()

    categories = {}
    for server in catalog["servers"]:
        cat = server["category"]
        categories[cat] = categories.get(cat, 0) + 1

    print_header("Categories")
    print()

    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"  {Colors.header(f'{cat:20}')} {Colors.info(str(count))} servers")

    print()


def print_usage(show_examples: bool = False) -> None:
    """Print usage information."""
    print()
    print(Colors.bold("Find MCP Servers") + " - Search and install MCP servers")
    print()

    if show_examples:
        print(Colors.header("Usage:"))
        print()
        print(f"  {Colors.info('python')} {Path(__file__).name} <command> [options]")
        print()
        print(Colors.header("Commands:"))
        print()
        print(f"  {Colors.bold('search')} <query> [--category CAT]   Search by keyword")
        print(f"  {Colors.bold('list')} [--category CAT] [--installed]   List servers")
        print(f"  {Colors.bold('categories')}                    List all categories")
        print(f"  {Colors.bold('info')} <name>                     Show server details")
        print(f"  {Colors.bold('install')} <name> [--dry-run]      Install a server")
        print(f"  {Colors.bold('interactive')} [--category CAT]    Interactive selection")
        print(f"  {Colors.bold('fetch')}                          Update server catalog")
        print(f"  {Colors.bold('help')} [--examples]               Show this help")
        print()

        print(Colors.header("Options:"))
        print()
        print(f"  --category CAT       Filter by category")
        print(f"  --installed          Show only installed servers")
        print(f"  --dry-run            Show command without executing")
        print(f"  --fetch              Update catalog first")
        print()

        print(Colors.header("Examples:"))
        print()
        print(f"  # Search for filesystem servers")
        print(f"  {Colors.info('python')} {Path(__file__).name} search filesystem")
        print()
        print(f"  # List all database servers")
        print(f"  {Colors.info('python')} {Path(__file__).name} list --category database")
        print()
        print(f"  # Show detailed info about sqlite server")
        print(f"  {Colors.info('python')} {Path(__file__).name} info sqlite")
        print()
        print(f"  # Install filesystem server (dry run)")
        print(f"  {Colors.info('python')} {Path(__file__).name} install filesystem --dry-run")
        print()
        print(f"  # Interactive selection")
        print(f"  {Colors.info('python')} {Path(__file__).name} interactive")
        print()
        print(f"  # Update catalog first")
        print(f"  {Colors.info('python')} {Path(__file__).name} fetch")
        print()

        print(Colors.header("Categories:"))
        print()
        print(f"  {', '.join([
            'database', 'file-access', 'web', 'api', 'productivity',
            'media', 'development', 'ai', 'communication', 'data', 'general'
        ])}")
        print()
    else:
        print(f"  {Colors.info('python')} {Path(__file__).name} <command>")
        print(f"  Use {Colors.info('--examples')} for detailed usage")
        print()


def main() -> int:
    """
    Main entry point.

    Returns:
        Exit code
    """
    init_colors()

    # Check for --fetch flag (update catalog before running command)
    fetch_first = "--fetch" in sys.argv
    if fetch_first:
        sys.argv.remove("--fetch")
        if fetch_catalog() != 0:
            return 1

    if len(sys.argv) < 2:
        print_usage()
        return 1

    command = sys.argv[1].lower()

    # Parse command
    if command == "search":
        if len(sys.argv) < 3:
            print(f"{Colors.error_mark()} Missing search query")
            print(f"  Usage: {Colors.info('python')} {Path(__file__).name} search <query>")
            return 1

        query = sys.argv[2]
        category = None

        # Parse options
        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == "--category" and i + 1 < len(sys.argv):
                category = sys.argv[i + 1]
                i += 2
            else:
                i += 1

        search(query, category)

    elif command == "list":
        category = None
        show_installed = False

        # Parse options
        i = 2
        while i < len(sys.argv):
            if sys.argv[i] == "--category" and i + 1 < len(sys.argv):
                category = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == "--installed":
                show_installed = True
                i += 1
            else:
                i += 1

        list_servers(category, show_installed)

    elif command == "categories":
        list_categories()

    elif command == "info":
        if len(sys.argv) < 3:
            print(f"{Colors.error_mark()} Missing server name")
            print(f"  Usage: {Colors.info('python')} {Path(__file__).name} info <name>")
            return 1

        info(sys.argv[2], show_install=True)

    elif command == "install":
        if len(sys.argv) < 3:
            print(f"{Colors.error_mark()} Missing server name")
            print(f"  Usage: {Colors.info('python')} {Path(__file__).name} install <name>")
            return 1

        dry_run = "--dry-run" in sys.argv
        install(sys.argv[2], dry_run=dry_run)

    elif command == "interactive":
        category = None

        # Parse options
        i = 2
        while i < len(sys.argv):
            if sys.argv[i] == "--category" and i + 1 < len(sys.argv):
                category = sys.argv[i + 1]
                i += 2
            else:
                i += 1

        interactive_select(category)

    elif command == "fetch":
        return fetch_catalog()

    elif command in ("help", "-h", "--help"):
        print_usage(show_examples=True)

    else:
        print(f"{Colors.error_mark()} Unknown command: {command}")
        print_usage()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
