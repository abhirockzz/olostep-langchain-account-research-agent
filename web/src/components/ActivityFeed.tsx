// Live view of what the agent is doing: the coordinator's search, then one card per company.
// When the run ends, it folds into a one-line summary so the results come first.

import {
  useToolCalls,
  type AnyStream,
  type AssembledToolCall,
  type SubagentDiscoverySnapshot,
} from "@langchain/react";

import type { Fit } from "../types";

// "https://www.outvid.ai/pricing/" -> "outvid.ai/pricing"
function shortUrl(url: string): string {
  try {
    const { hostname, pathname } = new URL(url);
    return (hostname.replace(/^www\./, "") + pathname).replace(/\/$/, "");
  } catch {
    return url;
  }
}

// Turns an Olostep tool call into one readable line.
function describe(call: AssembledToolCall): string {
  const input = (call.input ?? {}) as Record<string, string>;
  switch (call.name) {
    case "search_web":
      return `Searching the web: "${input.query}"`;
    case "create_map":
      return `Finding pages on ${shortUrl(input.url ?? input.website_url ?? "")}`;
    case "scrape_website": {
      const url = input.url ?? input.url_to_scrape ?? "";
      if (input.parser) {
        // The funding lookup scrapes a Google results page; show the company it looked up.
        const query = new URL(url).searchParams.get("q") ?? "";
        return `Funding lookup: ${query.replace(/\s*funding raised$/, "")}`;
      }
      return `Reading ${shortUrl(url)}`;
    }
    default:
      return call.name;
  }
}

function ToolCallLine({ call }: { call: AssembledToolCall }) {
  return (
    <li className={`status-${call.status}`}>
      {describe(call)}
      {call.status === "error" && <span className="error-text"> (failed)</span>}
    </li>
  );
}

// The task description names the domain; show it as the card title.
function domainFrom(subagent: SubagentDiscoverySnapshot): string {
  const match = subagent.taskInput?.match(/[a-z0-9-]+(\.[a-z0-9-]+)+/i);
  return match?.[0] ?? subagent.name;
}

// A finished researcher returns its Account as JSON; read the fit from it if we can.
function fitFrom(output: unknown): Fit | undefined {
  let value = output;
  if (value && typeof value === "object" && "content" in value) value = (value as { content: unknown }).content;
  if (typeof value === "string") {
    try {
      value = JSON.parse(value);
    } catch {
      return undefined;
    }
  }
  const fit = (value as { fit?: unknown } | null)?.fit;
  return fit === "strong" || fit === "possible" || fit === "weak" ? fit : undefined;
}

function CompanyCard({ stream, subagent }: { stream: AnyStream; subagent: SubagentDiscoverySnapshot }) {
  const toolCalls = useToolCalls(stream, subagent);
  const fit = subagent.status === "complete" ? fitFrom(subagent.output) : undefined;
  return (
    <div className="activity-card">
      <div className="activity-head">
        <strong>{domainFrom(subagent)}</strong>
        {fit ? (
          <span className={`badge fit-${fit}`}>{fit}</span>
        ) : (
          <span className={`badge status-${subagent.status}`}>{subagent.status}</span>
        )}
      </div>
      <ul>
        {toolCalls.map((call) => (
          <ToolCallLine key={call.callId} call={call} />
        ))}
      </ul>
      {subagent.error && <p className="error-text">{subagent.error}</p>}
    </div>
  );
}

export function ActivityFeed({ stream, stopped }: { stream: AnyStream; stopped: boolean }) {
  const searches = (stream.toolCalls as AssembledToolCall[]).filter((call) => call.name === "search_web");
  const subagents = [...stream.subagents.values()];
  const done = subagents.filter((s) => s.status !== "running").length;
  const finished = !stream.isLoading;

  // While a run starts, the server connects to Olostep's MCP server and the agent plans its
  // first step, which takes several seconds: show that instead of an empty page.
  const starting = !finished && searches.length === 0 && subagents.length === 0;
  if (finished && searches.length === 0 && subagents.length === 0) return null;

  const query = (searches[0]?.input as { query?: string } | undefined)?.query;
  const summary = stopped
    ? subagents.length === 0
      ? "stopped before researching any companies"
      : `stopped after researching ${done} of ${subagents.length} companies`
    : finished
    ? [query && `searched "${query}"`, `researched ${subagents.length} companies`].filter(Boolean).join(" · ")
    : starting
    ? "starting the agent and connecting to Olostep's MCP server…"
    : subagents.length === 0
    ? "finding companies…"
    : `researched ${done} of ${subagents.length} companies`;

  return (
    // Remounts when the run finishes, so it starts open while running and folded afterwards.
    <details key={finished ? "done" : "live"} open={!finished} className="card activity">
      <summary>
        <strong>Activity:</strong> <span className="muted">{summary}</span>
        {finished && <span className="muted show-hint"> (show details)</span>}
      </summary>
      {searches.length > 0 && (
        <ul>
          {searches.map((call) => (
            <ToolCallLine key={call.callId} call={call} />
          ))}
        </ul>
      )}
      {subagents.length > 0 && (
        <div className="activity-grid">
          {subagents.map((subagent) => (
            <CompanyCard key={subagent.id} stream={stream} subagent={subagent} />
          ))}
        </div>
      )}
    </details>
  );
}
