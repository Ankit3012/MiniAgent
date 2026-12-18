import { Menu, X } from 'lucide-react';
import { useState } from 'react';
import Sidebar from './components/Sidebar.jsx';
import { useMiniAgent } from './useMiniAgent.js';
import { navigate, useRoute } from './useRoute.js';
import ChatView from './views/ChatView.jsx';
import ToolsView from './views/ToolsView.jsx';
import UsageView from './views/UsageView.jsx';

export default function App() {
  const agent = useMiniAgent();
  const route = useRoute();
  const [menuOpen, setMenuOpen] = useState(false);

  if (agent.phase !== 'ready') {
    return (
      <main className="boot">
        {agent.phase === 'loading' ? (
          <p role="status">Opening MiniAgent…</p>
        ) : (
          <>
            <h1>MiniAgent could not start</h1>
            <p>{agent.bootError}</p>
            <button className="button primary" onClick={agent.retryBoot}>
              Try again
            </button>
          </>
        )}
      </main>
    );
  }

  const remove = async (id) => {
    if ((await agent.remove(id)) && route.id === id) navigate('/');
  };

  return (
    <div className="app">
      <Sidebar
        open={menuOpen}
        onClose={() => setMenuOpen(false)}
        route={route}
        sessions={agent.sessions}
        status={agent.status}
        onRename={agent.rename}
        onDelete={remove}
      />
      <main className="main">
        <button className="icon-button menu-button" aria-label="Open menu" onClick={() => setMenuOpen(true)}>
          <Menu size={20} />
        </button>
        {agent.notice && (
          <div className="notice" role="alert">
            <span>{agent.notice}</span>
            <button className="icon-button" aria-label="Dismiss" onClick={agent.clearNotice}>
              <X size={16} />
            </button>
          </div>
        )}
        {route.view === 'usage' && <UsageView />}
        {route.view === 'tools' && <ToolsView />}
        {route.view === 'chat' && <ChatView key={route.id ?? 'new'} id={route.id} agent={agent} />}
      </main>
    </div>
  );
}
