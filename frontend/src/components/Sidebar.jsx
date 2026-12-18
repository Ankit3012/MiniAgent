import { BarChart3, Plus, Wrench, X } from 'lucide-react';
import SessionItem from './SessionItem.jsx';

function Status({ ok, children }) {
  return (
    <li>
      <span className={`dot ${ok ? 'ok' : 'bad'}`} aria-hidden="true" />
      {children}
    </li>
  );
}

export default function Sidebar({ open, onClose, route, sessions, status, onRename, onDelete }) {
  const link = (view) => ({
    href: `#/${view}`,
    className: 'nav-link',
    onClick: onClose,
    'aria-current': route.view === view ? 'page' : undefined,
  });

  return (
    <>
      {open && <div className="scrim" onClick={onClose} />}
      <aside className={`sidebar ${open ? 'open' : ''}`}>
        <div className="brand">
          <img src="/favicon.svg" alt="" width="28" height="28" />
          <span>MiniAgent</span>
          <button className="icon-button close-button" aria-label="Close menu" onClick={onClose}>
            <X size={18} />
          </button>
        </div>
        <a className="button primary" href="#/" onClick={onClose}>
          <Plus size={16} aria-hidden="true" /> New chat
        </a>

        <nav className="sessions" aria-label="Chats">
          {sessions.length === 0 ? (
            <p className="muted">Your chats will appear here.</p>
          ) : (
            <ul>
              {sessions.map((session) => (
                <SessionItem
                  key={session.id}
                  session={session}
                  active={route.id === session.id}
                  onOpen={onClose}
                  onRename={onRename}
                  onDelete={onDelete}
                />
              ))}
            </ul>
          )}
        </nav>

        <nav className="pages" aria-label="Pages">
          <a {...link('usage')}>
            <BarChart3 size={16} aria-hidden="true" /> Usage
          </a>
          <a {...link('tools')}>
            <Wrench size={16} aria-hidden="true" /> Tool activity
          </a>
        </nav>
        {status && (
          <ul className="status-list">
            <Status ok={status.ai_configured}>
              {status.ai_configured ? status.model : 'No OpenAI key set'}
            </Status>
            <Status ok={status.mcp_connected}>
              {status.mcp_connected
                ? `${status.tools.length} MCP tools connected`
                : 'MCP server not connected'}
            </Status>
          </ul>
        )}
      </aside>
    </>
  );
}
