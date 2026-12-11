"""Olostep's tools, discovered from its MCP server once and shared by every run.

Discovery (connect, then list the tools) takes a few seconds and returns the same tools
every time, so the server does it once at startup (see app.py) instead of at the start of
each run. Each tool call still opens its own MCP session, so a dropped connection only
fails the calls in flight at that moment, not the rest of the run.

This lives in its own module, imported as `account_research.olostep` by both app.py and
graph.py, so both share one copy: the Agent Server loads those two files by path.
"""

import os

from fastmcp.client import Client
from langchain.mcp import MCPAdapter

OLOSTEP_MCP_URL = "https://mcp.olostep.com/mcp"

_tools: list | None = None


async def load_olostep_tools() -> list:
    """Return Olostep's MCP tools as LangChain tools, discovering them on the first call."""
    global _tools
    if _tools is None:
        client = Client(OLOSTEP_MCP_URL, auth=os.environ["OLOSTEP_API_KEY"])
        async with MCPAdapter(client) as adapter:
            _tools = await adapter.list_tools()
    return _tools
