import { RotateCcw } from 'lucide-react';
import { useEffect, useRef } from 'react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import Composer from '../components/Composer.jsx';
import ToolCall from '../components/ToolCall.jsx';
import { formatNumber } from '../format.js';
import { NEW_CHAT } from '../useMiniAgent.js';

const EXAMPLES = [
  'What is 18.5% of 2,340?',
  'Count the words in: The quick brown fox jumps over the lazy dog.',
  'Explain what an MCP server does in three sentences.',
];

const markdownComponents = {
  a: ({ href, children }) => (
    <a href={href} target="_blank" rel="noreferrer">
      {children}
    </a>
  ),
};

function Message({ message, toolCalls, waiting, canRetry, onRetry }) {
  if (message.role === 'assistant') {
    return (
      <article className="message assistant" aria-label="MiniAgent">
        {/* Images are left out, because loading one could leak chat text in its address. */}
        <Markdown remarkPlugins={[remarkGfm]} components={markdownComponents} disallowedElements={['img']}>
          {message.content}
        </Markdown>
      </article>
    );
  }
  return (
    <>
      <article className="message user" aria-label="You">
        {message.content}
      </article>
      {toolCalls.map((call) => (
        <ToolCall key={call.id} call={call} />
      ))}
      {canRetry && !waiting && (
        <div className="reply-error" role="alert">
          <span>{message.error ?? 'This message has no reply yet.'}</span>
          <button className="button small" onClick={onRetry}>
            <RotateCcw size={14} aria-hidden="true" /> Try again
          </button>
        </div>
      )}
    </>
  );
}

export default function ChatView({ id, agent }) {
  const { loadSession } = agent;
  const draftKey = id ?? NEW_CHAT;
  const detail = id ? agent.details[id] : null;
  const pendingText = agent.pending[draftKey];
  const waiting = pendingText !== undefined;
  const messages = detail?.messages ?? [];
  const end = useRef(null);

  // Load once for each chat. A chat that is waiting for its reply updates itself.
  const needsLoad = Boolean(id) && !detail;
  useEffect(() => {
    if (needsLoad) loadSession(id);
  }, [id, needsLoad, loadSession]);

  useEffect(() => {
    end.current?.scrollIntoView?.({ block: 'end' });
  }, [messages.length, waiting]);

  if (needsLoad) {
    return (
      <p className="page muted" role="status">
        Loading chat…
      </p>
    );
  }
  if (detail?.error) {
    return (
      <div className="page">
        <h1>This chat could not be opened</h1>
        <p>{detail.error}</p>
        <button className="button" onClick={() => loadSession(id)}>
          Try again
        </button>
      </div>
    );
  }

  const empty = messages.length === 0 && !waiting;
  return (
    <div className="chat">
      <header className="chat-header">
        <h1>{detail?.title ?? 'New chat'}</h1>
        {detail?.tokens && (
          <span className="muted" title="Tokens used by this chat, as reported by OpenAI">
            {formatNumber(detail.tokens.total_tokens)} tokens
          </span>
        )}
      </header>
      <div className="messages">
        <div className="thread">
          {empty && (
            <div className="welcome">
              <h2>What can I help with?</h2>
              <p className="muted">MiniAgent can use a calculator and a text analyzer while it answers.</p>
              <ul>
                {EXAMPLES.map((text) => (
                  <li key={text}>
                    <button onClick={() => agent.send(id, text)}>{text}</button>
                  </li>
                ))}
              </ul>
            </div>
          )}
          {messages.map((message, index) => (
            <Message
              key={message.id}
              message={message}
              toolCalls={detail.tool_calls.filter((call) => call.message_id === message.id)}
              waiting={waiting}
              canRetry={index === messages.length - 1}
              onRetry={() => agent.retry(id)}
            />
          ))}
          {pendingText && (
            <article className="message user" aria-label="You">
              {pendingText}
            </article>
          )}
          {waiting && (
            <p className="thinking" role="status">
              MiniAgent is working on it…
            </p>
          )}
          <div ref={end} />
        </div>
      </div>
      <Composer
        value={agent.drafts[draftKey] ?? ''}
        onChange={(text) => agent.setDraft(draftKey, text)}
        onSend={(text) => agent.send(id, text)}
        busy={waiting}
      />
    </div>
  );
}
