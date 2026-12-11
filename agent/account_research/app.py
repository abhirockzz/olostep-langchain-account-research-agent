"""Startup hook for the Agent Server: discovers Olostep's tools before the server takes any runs.

`langgraph.json` points to this app under "http". It adds no routes, only a lifespan.
If Olostep can't be reached, the server doesn't start: the agent can't do anything without
it, so it's better to find out right away.
"""

import contextlib

from starlette.applications import Starlette

from account_research.olostep import OLOSTEP_MCP_URL, load_olostep_tools


@contextlib.asynccontextmanager
async def lifespan(app: Starlette):
    try:
        await load_olostep_tools()
    except Exception as error:
        raise RuntimeError(
            f"Couldn't load Olostep's tools from {OLOSTEP_MCP_URL}. "
            "Check OLOSTEP_API_KEY in agent/.env and your network, then restart the server."
        ) from error
    yield


app = Starlette(lifespan=lifespan)
