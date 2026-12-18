import { api } from '../api.js';
import Page from '../components/Page.jsx';
import ToolCall from '../components/ToolCall.jsx';
import { formatTime } from '../format.js';
import { useLoad } from '../useLoad.js';

const loadTools = async () => {
  const [status, calls] = await Promise.all([api.status(), api.toolCalls()]);
  return { status, calls };
};

export default function ToolsView() {
  const { data, error, reload } = useLoad(loadTools);
  return (
    <Page
      title="Tool activity"
      intro="Tools run on MiniAgent's own MCP server. Open a call to see its input and result."
      error={error}
      loading={!data && !error}
      onRetry={reload}
    >
      {data && (
        <>
          <section className="card">
            <h2>Available tools</h2>
            {data.status.mcp_connected ? (
              <dl className="tools">
                {data.status.tools.map((tool) => (
                  <div key={tool.name}>
                    <dt>
                      <code>{tool.name}</code>
                    </dt>
                    <dd>{tool.description.split('\n')[0]}</dd>
                  </div>
                ))}
              </dl>
            ) : (
              <p>The MCP server is not connected. MiniAgent is trying to reconnect.</p>
            )}
          </section>
          <section>
            <h2>Recent calls</h2>
            {data.calls.length === 0 ? (
              <p className="muted">No tools have run yet. Ask MiniAgent to calculate something.</p>
            ) : (
              <ul className="calls">
                {data.calls.map((call) => (
                  <li key={call.id}>
                    <ToolCall call={call}>
                      <time dateTime={call.created_at}>{formatTime(call.created_at)}</time>
                    </ToolCall>
                    <a href={`#/chat/${call.session_id}`}>{call.session_title}</a>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </>
      )}
    </Page>
  );
}
