import type { Account } from "../types";

// One brief per company: why it fits, the details, and the pages the facts came from.
export function Briefs({ accounts }: { accounts: Account[] }) {
  return (
    <section>
      <h2>Briefs</h2>
      {accounts.map((account) => (
        <article key={account.domain} id={account.domain} className="card brief">
          <div className="section-head">
            <h3>
              {account.company} <span className="muted">{account.domain}</span>
            </h3>
            <span className={`badge fit-${account.fit}`}>{account.fit} fit</span>
          </div>
          <p>{account.reason}</p>
          <dl>
            <dt>What they do</dt>
            <dd>{account.what_they_do}</dd>
            <dt>Stage or size</dt>
            <dd>{account.stage_or_size}</dd>
            <dt>Pricing</dt>
            <dd>{account.pricing_model}</dd>
            <dt>Hiring</dt>
            <dd>{account.hiring_signal}</dd>
          </dl>
          <p className="muted">Sources</p>
          <ul className="sources">
            {account.sources.map((url) => (
              <li key={url}>
                <a href={url} target="_blank" rel="noreferrer">
                  {url}
                </a>
              </li>
            ))}
          </ul>
        </article>
      ))}
    </section>
  );
}
