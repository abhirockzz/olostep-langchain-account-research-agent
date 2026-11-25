import { downloadCsv } from "../csv";
import type { AccountList } from "../types";

// The first sentence of the reason, so the table stays scannable. The full text is in the brief.
function firstSentence(text: string): string {
  return text.split(/(?<=[.!?])\s/)[0];
}

export function ResultsTable({ result }: { result: AccountList }) {
  const { accounts, note } = result;

  return (
    <section className="card">
      <div className="section-head">
        <h2>Results</h2>
        <button onClick={() => downloadCsv(accounts)} disabled={accounts.length === 0}>
          Download CSV
        </button>
      </div>
      {note && <p className="note">{note}</p>}
      <p className="muted">
        A quick view of each company. Open its full brief below for the details and the pages each fact came from.
      </p>
      <table>
        <thead>
          <tr>
            <th>Company</th>
            <th>Fit</th>
            <th>Why</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {accounts.map((account) => (
            <tr key={account.domain}>
              <td>
                <strong>{account.company}</strong>
                <div className="muted">{account.domain}</div>
              </td>
              <td>
                <span className={`badge fit-${account.fit}`}>{account.fit}</span>
              </td>
              <td>{firstSentence(account.reason)}</td>
              <td className="nowrap">
                <a href={`#${account.domain}`}>Full brief ↓</a>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
