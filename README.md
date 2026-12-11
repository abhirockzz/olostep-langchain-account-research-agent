# Account research agent

Describe the companies you're looking for in one line. The agent reads each company's website and rates how well it fits, with a reason and the pages it used.

![The agent researching 11x, Laxis and Resend: it reads each company's site, rates the fit, and shows a results table with a full brief per company](docs/demo.gif)

You can use it two ways:
- **Let it find companies.** Give only the description. The agent searches the web for matching companies, then researches them.
- **Bring your own list.** Give the description plus the domains you already have, one per line. The agent skips the search and researches those.

It's built with [LangChain Deep Agents](https://docs.langchain.com/oss/python/deepagents/overview), the [Olostep MCP server](https://github.com/olostep/olostep-mcp-server) for web data, and a React frontend that streams the agent's work as it happens.

For example, "Companies building AI agents that research sales prospects. They need live web data, so they could be Olostep customers." returns a table like this (shortened), with a brief per company and a CSV download:

| Company | Fit | Why |
|---|---|---|
| Laxis | strong | Markets an AI sales agent that scours the web to build a prospect view, then uses that research for tailored outreach |
| KnowledgeNet.ai | strong | Connects AI assistants to live LinkedIn, company, Google Maps, Reddit and job-posting data to research prospects |
| Parallel | possible | Its sales offering researches accounts with real-time web data, but it sells research APIs rather than a sales agent |

A language model makes each judgment, so a fit can differ between runs, most often between strong and possible. The reason and the sources show what it was based on.

## How it works

![How the account research agent works](docs/how-it-works.svg)

1. **Find companies.** If you don't give domains, the coordinator rewrites your description as the tagline those companies would put on their homepage, and runs one Olostep search. It keeps up to 5 results that are on a company's own site.
2. **Research each company, in parallel.** A `company_researcher` subagent per company:
   - maps the site to find its about, pricing and careers pages (`create_map`)
   - reads 2–3 of them, plus the job board if the careers page links to one (`scrape_website`)
   - if funding or size is still unknown, searches Google for the company name through Olostep's `@olostep/google-search` parser (`scrape_website` again)
3. **Rate.** Each company gets a strong, possible or weak fit, a reason, and its sources. The coordinator returns everything as structured output, which the UI renders as a table and briefs.

The agent uses three Olostep tools and nothing else: `search_web`, `create_map` and `scrape_website`. The other tools on the MCP server are filtered out in code.

## Prerequisites

You'll need a few things installed and two API keys:

- [uv](https://docs.astral.sh/uv/getting-started/installation/), for the Python side. It installs Python 3.12 for you, so you don't need Python already.
- [Node.js](https://nodejs.org/) 20.19+ or 22.12+, which comes with npm, for the web app.
- An [OpenAI API key](https://platform.openai.com/api-keys). The agent uses `gpt-6-luna` by default; you can switch models later (see [Customizing](#customizing)).
- An [Olostep API key](https://www.olostep.com/auth). The free tier is enough to try it out (see [Cost](#cost)).

## Quick start

You'll run two things side by side: the agent server and the web app. Setup takes a few minutes.

First, get the code:

```bash
git clone https://github.com/abhirockzz/olostep-langchain-account-research-agent.git
cd olostep-langchain-account-research-agent
```

### 1. Start the agent

Open a terminal and go to the `agent` folder. Make your own copy of the settings file:

```bash
cd agent
cp .env.example .env
```

Now open `agent/.env` in your editor and paste in your two keys:

```
OPENAI_API_KEY=sk-...
OLOSTEP_API_KEY=...
```

Then install the dependencies and start the agent server:

```bash
uv sync
uv run langgraph dev --no-browser
```

The first install may take a minute. When the server is ready, the log shows `API: http://127.0.0.1:2024`. Keep this terminal open while you use the app.

### 2. Start the web app

Open a second terminal, go back to the repository folder, and start the web app:

```bash
cd web
npm install
npm run dev
```

You'll see `Local: http://localhost:5173/`. Open [http://localhost:5173](http://localhost:5173) in your browser, and you should see the search form.

### 3. Run your first search

The easiest way to start is with a built-in example. Under the form, click **Find companies** (the agent finds the companies for you) or **Use my list** (it researches a short list we've picked). That fills in the form; then click **Research**.

Prefer to type it yourself? Here's what each example contains.

#### Let the agent find companies

In **Who are you looking for?**, enter:

```
Companies building AI agents that research sales prospects. They need live web data, so they could be Olostep customers.
```

Leave **Company domains** empty and click **Research**.

Here's what happens next:
- Under **Activity**, you'll see the search the agent ran, then a card for each company it found, listing the pages it reads as it goes.
- After 1–3 minutes, **Results** shows each company's fit with a short reason. Most of that time is spent reading websites, and a large site can take a minute or more on its own.
- Click **Full brief ↓** on any row for the details and the page each fact came from.
- Click **Download CSV** to save everything as `accounts.csv`.

Changed your mind partway through? Click **Stop**. The run stops on the server too, so it won't start any more Olostep or model calls.

#### Research your own list

If you already have companies in mind, say from a CRM export or an event's attendee list, give them to the agent directly. Enter the same description in **Who are you looking for?**, and put one domain per line in **Company domains**:

```
11x.ai
laxis.com
resend.com
```

This time there's no search step: the agent goes straight to the three websites. Resend, an email API, should come out as a weak fit. 11x and Laxis, which build AI sales agents, usually come out strong.

## Cost

Each Olostep call uses credits; see [Olostep pricing](https://www.olostep.com/pricing) for current rates. When this was written, a run that finds 5 companies used about 40 credits, and a run on your own list about 5 per company. Model usage is billed by your model provider. Your remaining credits are in the [Olostep dashboard](https://www.olostep.com/dashboard/).

The agent reads each company's own pages rather than using Olostep's Answers tool. That keeps runs cheap and gives a source link for every fact.

## Checking your setup without the UI

If something isn't working, or you'd rather use the terminal, the scripts in `agent/scripts/` talk to Olostep and the agent directly. Run them from the `agent` folder.

To check that your Olostep key works, list the tools on Olostep's MCP server. This doesn't use any credits:

```bash
uv run --env-file .env scripts/smoke_mcp.py
```

You should see `8 tools:` and their names.

To run the agent from the terminal, keep the server from step 1 running, then:

```bash
uv run --env-file .env scripts/run_test.py
```

That lets the agent find the companies. To research your own list instead, add the domains:

```bash
uv run --env-file .env scripts/run_test.py firecrawl.dev resend.com
```

The script prints each step as it happens, then the results and the credits used. It also saves the full run in `agent/runs/`, so you can look at it later.

## How it's built

- **Olostep through MCP.** `olostep.py` connects to the hosted server at `https://mcp.olostep.com/mcp` with LangChain's [`MCPAdapter`](https://docs.langchain.com/oss/python/langchain/mcp), using your Olostep key as a bearer token. There's no Olostep wrapper code: the tools and their descriptions come from the server.
- **Tools discovered once, at startup.** Discovering the tools takes a few seconds, so `app.py` does it when the Agent Server starts (a lifespan hook, set under `http` in `langgraph.json`), and every run reuses them. If Olostep can't be reached, the server doesn't start. Each tool call still opens its own MCP session, so a dropped connection only fails the calls in flight at that moment.
- **Graph factory.** `langgraph.json` points to `make_graph`, an async context manager. It gives the agent Olostep's tools only for real runs, and returns the same graph without tools when the server just reads its schema. See [Rebuild graph at runtime](https://docs.langchain.com/langsmith/graph-rebuild).
- **Coordinator and subagent.** The coordinator only has `search_web` and the built-in `task` tool. `company_researcher` only has `create_map` and `scrape_website`, and returns one `Account` through its own `response_format`. The coordinator returns an `AccountList`.
- **Structured output.** The final result is in the thread state at `structured_response`. The UI reads it from `stream.values`.
- **Streaming UI.** `useStream` from [`@langchain/react`](https://docs.langchain.com/oss/python/deepagents/frontend/overview) gives the coordinator's tool calls (`stream.toolCalls`), one snapshot per researcher (`stream.subagents`), and each researcher's own tool calls (`useToolCalls(stream, subagent)`). The browser talks to `http://localhost:2024` directly, since `langgraph dev` allows cross-origin requests.

## Customizing

- **Model:** set `MODEL` in `agent/.env`, in LangChain's `provider:model` format. It defaults to `openai:gpt-6-luna`. Any other OpenAI model works as is. For another provider, add its LangChain package and API key, for example `uv add langchain-anthropic`, `ANTHROPIC_API_KEY=...` and `MODEL=anthropic:<model-id>`. Any [tool-calling chat model](https://docs.langchain.com/oss/python/deepagents/models) works. Restart `langgraph dev` after changing it.
- **What gets researched:** edit `RESEARCHER_PROMPT` in `prompts.py`, and add any new fields to `schema.py` and `web/src/types.ts`.
- **Olostep tools:** add tool names to `COORDINATOR_TOOLS` or `RESEARCHER_TOOLS` in `graph.py`. The tool names are listed in the [MCP server README](https://github.com/olostep/olostep-mcp-server#available-tools).
- **Number of companies:** the coordinator prompt caps discovery at 5. Raise it in `COORDINATOR_PROMPT`, keeping the credit cost in mind.

## Troubleshooting

- **`KeyError: 'OLOSTEP_API_KEY'`.** The key is missing from `agent/.env`. Check the file, and if you're running a script, make sure you included `--env-file .env`.
- **The agent server stops at startup with "Couldn't load Olostep's tools".** It couldn't reach Olostep's MCP server, or `OLOSTEP_API_KEY` is missing. Check `agent/.env` and your network, then start it again. (A wrong key doesn't stop the server: Olostep only checks it when a tool is called.)
- **The page shows "Something went wrong" as soon as you click Research.** The web app can't reach the agent server. Check that the first terminal is still running and shows `http://127.0.0.1:2024`.
- **The search finds fewer than 3 companies.** You'll see a note above the results. Try describing what those companies do, the way they'd say it on their homepage, or paste a list of domains instead.
- **Olostep says you're out of credits.** Check your balance in the [Olostep dashboard](https://www.olostep.com/dashboard/).

## Project layout

```
agent/                         Python agent, run with uv
├── langgraph.json             points the Agent Server at make_graph and the startup hook
├── .env.example               OPENAI_API_KEY, OLOSTEP_API_KEY, optional MODEL
├── account_research/
│   ├── olostep.py             discovers Olostep's MCP tools once
│   ├── app.py                 startup hook that loads them before the server takes runs
│   ├── graph.py               tool allowlists, create_deep_agent
│   ├── prompts.py             coordinator and researcher prompts
│   └── schema.py              structured output (Account, AccountList)
├── scripts/                   smoke_mcp.py, run_test.py
└── runs/                      runs saved by run_test.py
docs/                          how-it-works.svg (the diagram above)
web/                           React + Vite frontend
└── src/
    ├── App.tsx                useStream, form, results
    ├── components/            InputForm, ActivityFeed, ResultsTable, Briefs
    ├── csv.ts                 CSV download, built in the browser
    └── types.ts               mirrors schema.py
```
