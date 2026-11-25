// Mirrors the agent's Pydantic schema in agent/account_research/schema.py.

import type { BaseMessage } from "@langchain/core/messages";

export type Fit = "strong" | "possible" | "weak";

export interface Account {
  domain: string;
  company: string;
  what_they_do: string;
  stage_or_size: string;
  pricing_model: string;
  hiring_signal: string;
  fit: Fit;
  reason: string;
  sources: string[];
}

export interface AccountList {
  search_query: string | null;
  note: string | null;
  accounts: Account[];
}

// The parts of the agent's state the UI reads.
export interface AgentState {
  messages: BaseMessage[];
  structured_response?: AccountList;
}
