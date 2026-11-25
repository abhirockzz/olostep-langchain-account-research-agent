"""Run the agent on the local `langgraph dev` server and print what it did.

Start the server first (`uv run langgraph dev --no-browser`), then:
    uv run --env-file .env scripts/run_test.py                       # the agent finds the companies
    uv run --env-file .env scripts/run_test.py firecrawl.dev resend.com  # you give the domains

Prints each tool call as it happens, the structured response, and the Olostep credits used.
"""

import asyncio
import json
import os
import sys
import urllib.request
from pathlib import Path

from langgraph_sdk import get_client

CRITERIA = (
    "Companies building AI agents that research sales prospects. "
    "They need live web data, so they could be Olostep customers."
)


def olostep_credits() -> int:
    request = urllib.request.Request(
        "https://api.olostep.com/user/credits/info",
        headers={"Authorization": f"Bearer {os.environ['OLOSTEP_API_KEY']}"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)["credits"]


def print_tool_calls(namespace: str, update: dict):
    """Print the tool calls in one streamed state update."""
    for node_update in update.values():
        if not isinstance(node_update, dict):
            continue
        for message in node_update.get("messages", []):
            for call in message.get("tool_calls") or []:
                who = "subagent" if namespace else "coordinator"
                args = json.dumps(call["args"])[:120]
                print(f"[{who}] {call['name']} {args}")


async def main():
    credits_before = olostep_credits()
    client = get_client(url="http://127.0.0.1:2024")
    thread = await client.threads.create()

    domains = sys.argv[1:]
    message = f"Looking for: {CRITERIA}"
    if domains:
        message += "\n\nCompanies:\n" + "\n".join(domains)
    async for chunk in client.runs.stream(
        thread["thread_id"],
        "account_research",
        input={"messages": [{"role": "user", "content": message}]},
        stream_mode="updates",
        stream_subgraphs=True,
    ):
        if chunk.event.startswith("updates"):
            namespace = chunk.event.partition("|")[2]
            print_tool_calls(namespace, chunk.data)
        elif chunk.event == "error":
            print("ERROR:", chunk.data)

    state = await client.threads.get_state(thread["thread_id"])
    print("\nstructured_response:")
    print(json.dumps(state["values"].get("structured_response"), indent=2))
    credits_used = credits_before - olostep_credits()
    print(f"\nOlostep credits used: {credits_used}")

    # Save the whole run (input, messages, structured response) to review later.
    path = Path(__file__).parent.parent / "runs" / f"{thread['created_at'][:19].replace(':', '')}.json"
    path.parent.mkdir(exist_ok=True)
    run = {"credits_used": credits_used, **state["values"]}
    path.write_text(json.dumps(run, indent=2, default=str))
    print(f"Saved to {path}")


asyncio.run(main())
