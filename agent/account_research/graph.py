"""The account research agent: a deep agent that uses Olostep through MCP.

`langgraph.json` points to `make_graph`. The Agent Server calls it for every run,
and also for schema and state reads, which don't need the Olostep connection.
"""

import contextlib
import os

from deepagents import create_deep_agent
from fastmcp.client import Client
from langchain.agents.middleware import wrap_tool_call
from langchain.mcp import MCPAdapter
from langchain.messages import ToolMessage
from langgraph.errors import GraphBubbleUp
from langgraph_sdk.runtime import ServerRuntime

from account_research.prompts import COORDINATOR_PROMPT, RESEARCHER_PROMPT
from account_research.schema import Account, AccountList

# Any tool-calling chat model in LangChain's "provider:model" format; set MODEL in agent/.env to change it.
MODEL = os.environ.get("MODEL", "openai:gpt-6-luna")
OLOSTEP_MCP_URL = "https://mcp.olostep.com/mcp"

# Each agent gets only the Olostep tools it needs. The other MCP tools are left out
# to keep the agents focused and save credits (see research/pipeline-tests.md).
COORDINATOR_TOOLS = {"search_web"}  # find companies when the user gives no domains (15 credits)
RESEARCHER_TOOLS = {"create_map", "scrape_website"}  # find and read a company's pages (1 credit each)


@wrap_tool_call
async def report_tool_errors(request, handler):
    """Hand a failed tool call back to the model as an error message, so one failure doesn't end the run.

    The MCP adapter already does this for errors Olostep reports, but a dropped connection
    (e.g. mapping a very large site) raises. See https://docs.langchain.com/oss/python/langchain/tools.md
    """
    try:
        return await handler(request)
    except GraphBubbleUp:
        raise  # LangGraph control flow, not an error
    except Exception as error:
        return ToolMessage(
            content=f"Tool error: {error}",
            tool_call_id=request.tool_call["id"],
            status="error",
        )


def build_agent(olostep_tools: list):
    company_researcher = {
        "name": "company_researcher",
        "description": "Researches one company's website and rates its fit with the user's criteria.",
        "system_prompt": RESEARCHER_PROMPT,
        "tools": [t for t in olostep_tools if t.name in RESEARCHER_TOOLS],
        "response_format": Account,
        "middleware": [report_tool_errors],  # subagents don't inherit the coordinator's middleware
    }
    return create_deep_agent(
        model=MODEL,
        tools=[t for t in olostep_tools if t.name in COORDINATOR_TOOLS],
        system_prompt=COORDINATOR_PROMPT,
        subagents=[company_researcher],
        middleware=[report_tool_errors],
        response_format=AccountList,
    )


@contextlib.asynccontextmanager
async def make_graph(runtime: ServerRuntime):
    if runtime.execution_runtime:
        # A real run: connect to Olostep and load its tools.
        client = Client(OLOSTEP_MCP_URL, auth=os.environ["OLOSTEP_API_KEY"])
        async with MCPAdapter(client) as adapter:
            tools = await adapter.list_tools()
        yield build_agent(tools)
    else:
        # Schema and state reads: same graph shape, no Olostep connection.
        yield build_agent([])
