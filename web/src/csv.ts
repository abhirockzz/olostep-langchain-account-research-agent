// Builds a CSV from the results in the browser and downloads it. No server involved.

import type { Account } from "./types";

const COLUMNS: (keyof Account)[] = [
  "company",
  "domain",
  "fit",
  "reason",
  "what_they_do",
  "stage_or_size",
  "pricing_model",
  "hiring_signal",
  "sources",
];

// Quote every cell and double any quotes inside it, so commas and line breaks are safe.
function cell(value: string | string[]): string {
  const text = Array.isArray(value) ? value.join(" ") : value;
  return `"${text.replaceAll('"', '""')}"`;
}

export function toCsv(accounts: Account[]): string {
  const header = COLUMNS.join(",");
  const rows = accounts.map((account) => COLUMNS.map((column) => cell(account[column])).join(","));
  return [header, ...rows].join("\n");
}

export function downloadCsv(accounts: Account[]) {
  const blob = new Blob([toCsv(accounts)], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "accounts.csv";
  link.click();
  URL.revokeObjectURL(url);
}
