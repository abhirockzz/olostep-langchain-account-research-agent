"""Step 2 smoke test: connect to the hosted Olostep MCP server and list its tools.

Run: uv run --env-file .env scripts/smoke_mcp.py
Listing tools costs no Olostep credits.
"""

import asyncio
import os

from fastmcp.client import Client
from langchain.mcp import MCPAdapter

OLOSTEP_MCP_URL = "https://mcp.olostep.com/mcp"


async def main():
    client = Client(OLOSTEP_MCP_URL, auth=os.environ["OLOSTEP_API_KEY"])
    async with MCPAdapter(client) as adapter:
        tools = await adapter.list_tools()
    print(f"{len(tools)} tools:")
    for tool in tools:
        print(f"- {tool.name}")


asyncio.run(main())
