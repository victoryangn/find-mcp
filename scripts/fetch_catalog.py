#!/usr/bin/env python3
"""
Fetch MCP server catalog from multiple sources.

This script aggregates MCP server information from:
- awesome-mcp-servers (community curated list)
- modelcontextprotocol/servers (official reference servers)

The catalog is cached locally with expiration checking.
"""

import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# Configuration
SOURCES = {
    "awesome_mcp": {
        "url": "https://raw.githubusercontent.com/wong2/awesome-mcp-servers/main/README.md",
        "name": "awesome-mcp-servers",
    },
    "official_servers": {
        "url": "https://raw.githubusercontent.com/modelcontextprotocol/servers/main/README.md",
        "name": "modelcontextprotocol/servers",
    }
}

CATALOG_PATH = Path(__file__).parent.parent / "references" / "mcp_catalog.json"
CACHE_EXPIRY_HOURS = 24  # Refresh catalog every 24 hours


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

    @classmethod
    def success(cls, msg: str) -> str:
        return f"{cls.OKGREEN}{msg}{cls.ENDC}"

    @classmethod
    def error(cls, msg: str) -> str:
        return f"{cls.FAIL}{msg}{cls.ENDC}"

    @classmethod
    def warning(cls, msg: str) -> str:
        return f"{cls.WARNING}{msg}{cls.ENDC}"

    @classmethod
    def info(cls, msg: str) -> str:
        return f"{cls.OKCYAN}{msg}{cls.ENDC}"

    @classmethod
    def header(cls, msg: str) -> str:
        return f"{cls.HEADER}{msg}{cls.ENDC}"


def print_step(msg: str, emoji: str = "") -> None:
    """Print a step message with consistent formatting."""
    emoji = emoji or "  "
    print(f"{emoji} {msg}")


def print_error(msg: str) -> None:
    """Print an error message."""
    print(f"{Colors.error('ERROR')}: {msg}", file=sys.stderr)


def is_cache_valid() -> bool:
    """Check if the cached catalog is still valid."""
    if not CATALOG_PATH.exists():
        return False

    try:
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            catalog = json.load(f)

        last_updated = datetime.fromisoformat(
            catalog["last_updated"].replace("Z", "+00:00")
        )
        expiry = datetime.now(tz=last_updated.tzinfo) - timedelta(
            hours=CACHE_EXPIRY_HOURS
        )

        return last_updated > expiry
    except (json.JSONDecodeError, KeyError, ValueError):
        return False


def fetch_readme(url: str, timeout: int = 30) -> Optional[str]:
    """
    Fetch README content from a URL using curl.

    Args:
        url: The URL to fetch
        timeout: Request timeout in seconds

    Returns:
        The README content or None if fetch failed
    """
    try:
        result = subprocess.run(
            ["curl", "-fsSL", "--max-time", str(timeout), url],
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode == 0 and result.stdout:
            return result.stdout

        return None
    except (subprocess.SubprocessError, FileNotFoundError) as e:
        print_error(f"Failed to fetch {url}: {e}")
        return None


def parse_awesome_mcp_servers(readme: str) -> List[Dict]:
    """
    Parse MCP servers from awesome-mcp-servers README format.

    The format typically follows:
    - **[Server Name](url)** - Description
    """
    servers = []

    # Primary pattern: - **[name](url)** - description
    primary_pattern = r'-\s+\*\*\[([^\]]+)\]\(([^)]+)\)\*\*\s*-\s*([^\n]+)'

    # Secondary pattern: - [name](url) - description (for some sections)
    secondary_pattern = r'-\s+\[([^\]]+)\]\(([^)]+)\)\s*-\s*([^\n]+)'

    # Find current section for categorization
    section_pattern = r'^#{2,3}\s+(.+)$'
    current_section = "general"

    lines = readme.split('\n')
    for line in lines:
        # Check for section headers
        section_match = re.match(section_pattern, line)
        if section_match:
            current_section = section_match.group(1).strip().lower()
            continue

        # Try primary pattern first
        match = re.match(primary_pattern, line)
        if not match:
            match = re.match(secondary_pattern, line)

        if match:
            name = match.group(1).strip()
            url = match.group(2).strip()
            description = match.group(3).strip()

            # Skip non-GitHub links (usually not MCP servers)
            if "github.com" not in url.lower():
                continue

            servers.append({
                "name": name,
                "description": description,
                "repository": url,
                "category": categorize_server(name, description, current_section),
                "tags": extract_tags(name, description, url),
                "source": "awesome-mcp-servers"
            })

    return servers


def parse_official_servers(readme: str) -> List[Dict]:
    """
    Parse MCP servers from official modelcontextprotocol/servers README.

    Focuses on extracting reference server information.
    """
    servers = []

    # Pattern for official servers
    pattern = r'[*-]\s+\*\*([^\*]+)\*\*:\s+[`"\[]?([^\]`"]+)'

    for match in re.finditer(pattern, readme):
        name = match.group(1).strip()
        description = match.group(2).strip()

        # Build standard repository URL
        repo_url = f"https://github.com/modelcontextprotocol/servers/tree/main/src/{name.lower()}"

        servers.append({
            "name": name,
            "description": description,
            "repository": repo_url,
            "category": "official",
            "tags": ["official", "reference"],
            "source": "modelcontextprotocol"
        })

    return servers


def categorize_server(name: str, description: str, section: str = "general") -> str:
    """
    Categorize a server based on name, description, and section context.

    Args:
        name: Server name
        description: Server description
        section: Section name from README (for context)

    Returns:
        Category string
    """
    text = f"{name} {description} {section}".lower()

    # Category keywords with priority order
    categories = {
        "database": ["sql", "database", "postgres", "mysql", "sqlite", "mongodb", "redis", "prisma"],
        "file-access": ["file", "filesystem", "directory", "folder", "storage"],
        "web": ["web", "http", "fetch", "browser", "puppeteer", "playwright", "scrape", "crawl"],
        "api": ["api", "github", "slack", "notion", "google", "openai", "linear", "jira"],
        "productivity": ["note", "task", "calendar", "todo", "obsidian", "memory", "knowledge"],
        "media": ["image", "video", "audio", "media", "pdf", "document"],
        "development": ["git", "docker", "kubernetes", "ci/cd", "code", "build", "test"],
        "ai": ["ai", "llm", "model", "embedding", "vector", "openai", "anthropic", "claude"],
        "communication": ["slack", "discord", "telegram", "email", "message"],
        "data": ["csv", "json", "xml", "data", "etl", "transform"],
    }

    # Check categories in order
    for category, keywords in categories.items():
        if any(keyword in text for keyword in keywords):
            return category

    # Use section name if it matches a known category
    if section in categories:
        return section

    return "general"


def extract_tags(name: str, description: str, url: str = "") -> List[str]:
    """
    Extract relevant tags from server metadata.

    Args:
        name: Server name
        description: Server description
        url: Repository URL

    Returns:
        List of tags
    """
    text = f"{name} {description} {url}".lower()
    tags = []

    # Official tags
    if "modelcontextprotocol" in url or "official" in text:
        tags.append("official")

    # Language/framework tags
    language_tags = {
        "python": ["python", ".py"],
        "typescript": ["typescript", "ts", "javascript", "js", "node"],
        "go": ["go", "golang"],
        "rust": ["rust"],
        "java": ["java"],
    }

    for lang, indicators in language_tags.items():
        if any(indicator in text for indicator in indicators):
            tags.append(lang)
            break

    # Feature tags
    feature_tags = {
        "real-time": ["real-time", "realtime", "streaming"],
        "offline": ["offline", "local"],
        "cloud": ["cloud", "saas"],
    }

    for feature, indicators in feature_tags.items():
        if any(indicator in text for indicator in indicators):
            tags.append(feature)

    return tags


def deduplicate_servers(servers: List[Dict]) -> List[Dict]:
    """
    Remove duplicate servers based on name, keeping the most complete entry.

    Args:
        servers: List of server dictionaries

    Returns:
        Deduplicated list
    """
    seen = {}
    result = []

    for server in servers:
        name = server["name"].lower()

        if name not in seen:
            seen[name] = server
            result.append(server)
        else:
            # Merge if the new entry has more information
            existing = seen[name]
            if len(server.get("tags", [])) > len(existing.get("tags", [])):
                seen[name] = server
                result.remove(existing)
                result.append(server)

    return result


def build_install_command(server: Dict) -> Dict:
    """
    Build install command for a server.

    Args:
        server: Server dictionary

    Returns:
        Install command dict with 'command' and 'args' keys
    """
    name = server["name"]
    repo = server.get("repository", "")

    # Official MCP servers
    if "official" in server.get("tags", []) or "modelcontextprotocol/servers" in repo:
        return {
            "command": "npx",
            "args": ["-y", f"@modelcontextprotocol/server-{name}"]
        }

    # Community servers - try to detect package from repo
    if "github.com" in repo:
        # Extract potential package name from repo
        parts = repo.rstrip('/').split('/')
        if len(parts) >= 2:
            repo_name = parts[-1]
            return {
                "command": "npx",
                "args": ["-y", repo_name]
            }

    # Fallback
    return {
        "command": "npx",
        "args": ["-y", f"@modelcontextprotocol/server-{name}"]
    }


def merge_servers_by_name(servers: List[Dict]) -> List[Dict]:
    """
    Merge servers with the same name from different sources.

    Keeps the entry with more complete information and merges tags.
    """
    merged = {}

    for server in servers:
        name = server["name"].lower()

        if name not in merged:
            merged[name] = server
        else:
            # Merge tags
            existing_tags = set(merged[name].get("tags", []))
            new_tags = set(server.get("tags", []))
            merged[name]["tags"] = list(existing_tags | new_tags)

            # Prefer official source for repository
            if server.get("source") == "modelcontextprotocol":
                merged[name]["repository"] = server.get("repository", merged[name]["repository"])

            # Prefer longer description
            if len(server.get("description", "")) > len(merged[name].get("description", "")):
                merged[name]["description"] = server["description"]

    return list(merged.values())


def fetch_all_sources() -> List[Dict]:
    """
    Fetch and parse servers from all configured sources.

    Returns:
        Combined list of servers from all sources
    """
    all_servers = []

    for source_key, source_info in SOURCES.items():
        print_step(f"Fetching from {source_info['name']}...", "  ")

        readme = fetch_readme(source_info["url"])

        if readme:
            print_step(f"Fetched {len(readme)} bytes", "  ")

            # Parse based on source
            if source_key == "awesome_mcp":
                servers = parse_awesome_mcp_servers(readme)
            elif source_key == "official_servers":
                servers = parse_official_servers(readme)
            else:
                servers = []

            print_step(f"Found {len(servers)} servers", "  ")
            all_servers.extend(servers)
        else:
            print_error(f"Failed to fetch from {source_info['name']}")

    return all_servers


def build_catalog(servers: List[Dict]) -> Dict:
    """
    Build the final catalog structure.

    Args:
        servers: List of server dictionaries

    Returns:
        Complete catalog dictionary
    """
    # Merge and deduplicate
    servers = merge_servers_by_name(servers)
    servers = deduplicate_servers(servers)

    # Add install commands
    for server in servers:
        server["install"] = build_install_command(server)

    # Sort by name
    servers.sort(key=lambda s: s["name"].lower())

    now = datetime.now()

    return {
        "version": now.strftime("%Y.%m.%d"),
        "last_updated": now.isoformat() + "Z",
        "cache_expiry_hours": CACHE_EXPIRY_HOURS,
        "sources": list(SOURCES.values()),
        "server_count": len(servers),
        "servers": servers
    }


def print_catalog_summary(catalog: Dict) -> None:
    """Print a summary of the catalog statistics."""
    servers = catalog["servers"]

    print()
    print_step(Colors.header("Catalog Summary"))
    print_step(f"Version: {catalog['version']}")
    print_step(f"Last updated: {catalog['last_updated']}")
    print_step(f"Total servers: {Colors.bold(str(catalog['server_count']))}")

    # Category breakdown
    categories = {}
    for server in servers:
        cat = server["category"]
        categories[cat] = categories.get(cat, 0) + 1

    print()
    print_step(Colors.header("Categories"))
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"  {cat:20} {Colors.info(str(count))}")

    # Source breakdown
    sources = {}
    for server in servers:
        src = server.get("source", "unknown")
        sources[src] = sources.get(src, 0) + 1

    print()
    print_step(Colors.header("Sources"))
    for src, count in sorted(sources.items()):
        print(f"  {src:20} {Colors.info(str(count))}")


def save_catalog(catalog: Dict) -> None:
    """
    Save catalog to file.

    Args:
        catalog: Catalog dictionary
    """
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(CATALOG_PATH, "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)

    print()
    print_step(Colors.success(f"Catalog saved to {CATALOG_PATH}"))


def main(force_refresh: bool = False) -> int:
    """
    Main entry point.

    Args:
        force_refresh: Force refresh even if cache is valid

    Returns:
        Exit code (0 for success, 1 for failure)
    """
    print()
    print_step(Colors.header("MCP Server Catalog Fetcher"))
    print()

    # Check cache
    if not force_refresh and is_cache_valid():
        print_step(Colors.warning("Cache is still valid"), "  ")
        print_step(Colors.info(f"Use --force to refresh anyway"), "  ")

        # Show summary from cache
        with open(CATALOG_PATH, "r", encoding="utf-8") as f:
            catalog = json.load(f)

        print_catalog_summary(catalog)
        return 0

    if force_refresh:
        print_step(Colors.info("Force refresh requested"), "  ")
    else:
        print_step(Colors.info("Cache expired or missing"), "  ")

    # Fetch from all sources
    servers = fetch_all_sources()

    if not servers:
        print_error("No servers found from any source")
        return 1

    # Build and save catalog
    catalog = build_catalog(servers)
    save_catalog(catalog)

    # Print summary
    print_catalog_summary(catalog)

    return 0


if __name__ == "__main__":
    force = "--force" in sys.argv or "-f" in sys.argv
    sys.exit(main(force_refresh=force))
