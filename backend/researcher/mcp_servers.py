"""
MCP server configurations for the Investiva Researcher
"""
import os
from agents.mcp import MCPServerStdio


def create_playwright_mcp_server(timeout_seconds=60):
    """Create a Playwright MCP server instance for web browsing."""
    
    args = [
        "@playwright/mcp@latest",
        "--headless",
        "--isolated",
        "--no-sandbox",
        "--ignore-https-errors",
        "--user-agent",
        "Mozilla/5.0 (Windows NT 10.0; Win64; Win64; x64) AppleWebKit/537.36 Chrome/127.0 Safari/537.36"
    ]

    # Container / AWS runtime detection
    if os.path.exists("/.dockerenv") or os.environ.get("AWS_EXECUTION_ENV"):
        # Let Playwright automatically resolve installed Chromium
        pass

    return MCPServerStdio(
        params={
            "command": "npx",
            "args": args
        },
        client_session_timeout_seconds=timeout_seconds
    )