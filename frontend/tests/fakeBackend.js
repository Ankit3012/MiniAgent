import { vi } from 'vitest';

// A small in-memory copy of the backend's API, installed in place of fetch.
// `reply(content)` decides each answer: return text, or throw { status, message, unsaved }.
export function installFakeBackend({ reply = (text) => `Reply to ${text}`, sessions = [] } = {}) {
  const state = { sessions, reply, down: false, nextId: 1 };
  const time = '2026-01-01T10:00:00Z';
  const tokens = { input_tokens: 10, output_tokens: 5, total_tokens: 15 };

  const json = (status, data) =>
    new Response(status === 204 ? null : JSON.stringify(data), { status });
  const summary = ({ id, title }) => ({ id, title, created_at: time, updated_at: time });
  const detail = (s) => ({ ...summary(s), messages: s.messages, tool_calls: s.tool_calls, tokens });
  const add = (session, role, content) => {
    const message = { id: state.nextId++, role, content, error: null, created_at: time };
    session.messages.push(message);
    return message;
  };
  const answer = async (session, question) => {
    try {
      add(session, 'assistant', await state.reply(question.content, session, question));
      question.error = null;
      return json(200, detail(session));
    } catch (error) {
      if (error.unsaved) session.messages.pop();
      question.error = error.message;
      return json(error.status, { error: { code: 'test', message: error.message } });
    }
  };

  const handle = async (url, { method = 'GET', body } = {}) => {
    if (state.down) throw new TypeError('Failed to fetch');
    const data = body && JSON.parse(body);
    const [, , resource, id, action] = url.split('/');
    if (resource === 'guest') return json(200, { id: 'guest' });
    if (resource === 'status') {
      return json(200, {
        ai_configured: true,
        model: 'test-model',
        mcp_connected: true,
        tools: [{ name: 'calculator', description: 'Does arithmetic.\nMore.' }],
      });
    }
    if (resource === 'tool-calls') {
      return json(200, state.sessions.flatMap((s) => s.tool_calls.map((c) => ({ ...c, session_title: s.title }))));
    }
    if (resource === 'usage') {
      return json(200, {
        session_count: state.sessions.length,
        message_count: state.sessions.reduce((sum, s) => sum + s.messages.length, 0),
        tool_call_count: 0,
        ai_call_count: 7,
        tokens: { input_tokens: 1200, output_tokens: 300, total_tokens: 1500 },
        deleted_session_tokens: 40,
        sessions: state.sessions.map((s) => ({ ...summary(s), ...tokens, message_count: s.messages.length, tool_call_count: 0 })),
      });
    }
    if (!id) {
      if (method === 'GET') return json(200, state.sessions.map(summary));
      const session = makeSession(`s${state.nextId++}`, 'New chat');
      state.sessions.unshift(session);
      return json(201, summary(session));
    }
    const session = state.sessions.find((s) => s.id === id);
    if (!session) return json(404, { error: { code: 'session_not_found', message: 'This chat does not exist.' } });
    if (action === 'messages') {
      if (session.title === 'New chat') session.title = data.content;
      return answer(session, add(session, 'user', data.content));
    }
    if (action === 'retry') return answer(session, session.messages.at(-1));
    if (method === 'PATCH') session.title = data.title;
    if (method === 'DELETE') {
      state.sessions = state.sessions.filter((s) => s !== session);
      return json(204);
    }
    return json(200, method === 'GET' ? detail(session) : summary(session));
  };

  vi.stubGlobal('fetch', vi.fn(handle));
  return state;
}

export const makeSession = (id, title) => ({ id, title, messages: [], tool_calls: [] });
