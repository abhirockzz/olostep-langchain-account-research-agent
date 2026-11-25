import { useState, type FormEvent } from "react";

interface Props {
  running: boolean;
  hasRun: boolean;
  onSubmit: (description: string, domains: string[]) => void;
  onStop: () => void;
}

// One-click examples that fill in the form: one where the agent finds the companies, one with your own list.
// These are the inputs tested for the README.
const DESCRIPTION =
  "Companies building AI agents that research sales prospects. They need live web data, so they could be Olostep customers.";
const EXAMPLES = [
  { label: "Find companies", description: DESCRIPTION, domains: "" },
  { label: "Use my list", description: DESCRIPTION, domains: "11x.ai\nlaxis.com\nresend.com" },
];

export function InputForm({ running, hasRun, onSubmit, onStop }: Props) {
  const [description, setDescription] = useState("");
  const [domains, setDomains] = useState("");

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const domainList = domains
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean);
    onSubmit(description.trim(), domainList);
  }

  return (
    <form className="window" onSubmit={handleSubmit}>
      <div className="window-bar" aria-hidden="true">
        <span />
        <span />
        <span />
      </div>
      <div className="window-body">
        <label>
          Who are you looking for?
          <textarea
            rows={2}
            required
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Companies building AI agents that research sales prospects"
          />
        </label>
        <label>
          <span>
            Company domains{" "}
            <span className="muted">(optional, one per line; leave empty to let the agent find companies)</span>
          </span>
          <textarea
            rows={3}
            value={domains}
            onChange={(event) => setDomains(event.target.value)}
            placeholder={"e.g.\nfirecrawl.dev\nresend.com"}
          />
        </label>
        <div className="form-actions">
          <div className="examples">
            <span className="muted">Try an example:</span>
            {EXAMPLES.map((example) => (
              <button
                key={example.label}
                type="button"
                className="chip"
                disabled={running}
                onClick={() => {
                  setDescription(example.description);
                  setDomains(example.domains);
                }}
              >
                {example.label}
              </button>
            ))}
          </div>
          <div className="actions">
            {running && (
              <button type="button" className="secondary" onClick={onStop}>
                Stop
              </button>
            )}
            <button type="submit" disabled={running || !description.trim()}>
              {running ? "Researching…" : hasRun ? "Research again" : "Research"}
            </button>
          </div>
        </div>
      </div>
    </form>
  );
}
