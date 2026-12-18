import { api } from '../api.js';
import Page from '../components/Page.jsx';
import { formatNumber, formatTime, plural } from '../format.js';
import { useLoad } from '../useLoad.js';

function Stat({ label, value }) {
  return (
    <div className="stat">
      <dt>{label}</dt>
      <dd>{formatNumber(value)}</dd>
    </div>
  );
}

function TokenSplit({ tokens }) {
  const parts = [
    { key: 'input', label: 'Input', value: tokens.input_tokens },
    { key: 'output', label: 'Output', value: tokens.output_tokens },
  ];
  return (
    <section className="card">
      <h2>Tokens by direction</h2>
      <div className="split" aria-hidden="true">
        {parts.map((part) => (
          <span key={part.key} className={part.key} style={{ flexGrow: part.value }} title={`${part.label}: ${formatNumber(part.value)}`} />
        ))}
      </div>
      <ul className="legend">
        {parts.map((part) => (
          <li key={part.key}>
            <span className={`swatch ${part.key}`} aria-hidden="true" />
            {part.label} <strong>{formatNumber(part.value)}</strong>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function UsageView() {
  const { data, error, reload } = useLoad(api.usage);
  const largest = Math.max(1, ...(data?.sessions.map((s) => s.total_tokens) ?? []));
  return (
    <Page
      title="Usage"
      intro="Token counts come from Gemini's responses."
      error={error}
      loading={!data && !error}
      onRetry={reload}
    >
      {data && (
        <>
          <dl className="stats">
            <Stat label="Total tokens" value={data.tokens.total_tokens} />
            <Stat label="Messages" value={data.message_count} />
            <Stat label="Chats" value={data.session_count} />
            <Stat label="AI requests" value={data.ai_call_count} />
            <Stat label="Tool calls" value={data.tool_call_count} />
          </dl>
          {data.tokens.total_tokens > 0 && <TokenSplit tokens={data.tokens} />}
          <section className="card">
            <h2>By chat</h2>
            {data.sessions.length === 0 ? (
              <p className="muted">
                No chats yet. <a href="#/">Start one</a> to see its usage here.
              </p>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th scope="col">Chat</th>
                      <th scope="col" className="number">Messages</th>
                      <th scope="col" className="number">Tool calls</th>
                      <th scope="col" className="number">Input</th>
                      <th scope="col" className="number">Output</th>
                      <th scope="col">Total tokens</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.sessions.map((session) => (
                      <tr key={session.id}>
                        <td>
                          <a href={`#/chat/${session.id}`}>{session.title}</a>
                          <small className="muted">{formatTime(session.updated_at)}</small>
                        </td>
                        <td className="number">{formatNumber(session.message_count)}</td>
                        <td className="number">{formatNumber(session.tool_call_count)}</td>
                        <td className="number">{formatNumber(session.input_tokens)}</td>
                        <td className="number">{formatNumber(session.output_tokens)}</td>
                        <td>
                          <div className="meter">
                            <span className="track" aria-hidden="true">
                              <span style={{ width: `${(session.total_tokens / largest) * 100}%` }} />
                            </span>
                            {formatNumber(session.total_tokens)}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            {data.deleted_session_tokens > 0 && (
              <p className="muted">
                The total also includes {plural(data.deleted_session_tokens, 'token')} from deleted chats.
              </p>
            )}
          </section>
        </>
      )}
    </Page>
  );
}
