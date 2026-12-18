import { useCallback, useEffect, useState } from 'react';
import { api } from './api.js';
import { navigate } from './useRoute.js';

export const NEW_CHAT = 'new';

// Shared, so React's double mount in development cannot create two guests.
let guestRequest = null;

function startGuest() {
  guestRequest ??= api.startGuest().catch((error) => {
    guestRequest = null;
    throw error;
  });
  return guestRequest;
}

const withKey = (key, value) => (all) => ({ ...all, [key]: value });
const withoutKey = (key) => (all) => {
  const rest = { ...all };
  delete rest[key];
  return rest;
};

export function useMiniAgent() {
  const [phase, setPhase] = useState('loading');
  const [bootError, setBootError] = useState('');
  const [sessions, setSessions] = useState([]);
  const [status, setStatus] = useState(null);
  // These are keyed by chat id, so switching chats keeps drafts and waiting replies.
  const [details, setDetails] = useState({});
  const [pending, setPending] = useState({});
  const [drafts, setDrafts] = useState({});
  const [notice, setNotice] = useState('');

  const refresh = useCallback(async () => {
    const [nextSessions, nextStatus] = await Promise.all([api.listSessions(), api.status()]);
    setSessions(nextSessions);
    setStatus(nextStatus);
  }, []);

  const boot = useCallback(
    () =>
      startGuest()
        .then(refresh)
        .then(
          () => setPhase('ready'),
          (error) => {
            setBootError(error.message);
            setPhase('failed');
          },
        ),
    [refresh],
  );

  useEffect(() => {
    boot();
  }, [boot]);

  const loadSession = useCallback(async (id) => {
    try {
      const detail = await api.getSession(id);
      setDetails(withKey(id, detail));
      return detail;
    } catch (error) {
      setDetails(withKey(id, { error: error.message }));
      return null;
    }
  }, []);

  // Runs a request that ends with a reply, and shows whatever the server saved if it fails.
  const awaitReply = async (id, content, run) => {
    setPending(withKey(id, content));
    let saved = true;
    try {
      const detail = await run();
      setDetails(withKey(id, detail));
    } catch (error) {
      const before = details[id]?.messages?.length ?? 0;
      const detail = await loadSession(id);
      const last = detail?.messages.at(-1);
      saved = Boolean(detail) && detail.messages.length > before;
      // A saved message shows its own error. Anything else needs the notice.
      if (!last?.error || !saved) setNotice(error.message);
    }
    setPending(withoutKey(id));
    refresh().catch(() => {});
    return saved;
  };

  const send = async (chatId, text) => {
    const content = text.trim();
    if (!content) return;
    setNotice('');
    let id = chatId;
    if (!id) {
      setPending(withKey(NEW_CHAT, content));
      try {
        id = (await api.createSession()).id;
      } catch (error) {
        setNotice(error.message);
        return;
      } finally {
        setPending(withoutKey(NEW_CHAT));
      }
      setDetails(withKey(id, { id, title: 'New chat', messages: [], tool_calls: [], tokens: null }));
    }
    setDrafts(withoutKey(chatId ?? NEW_CHAT));
    if (!chatId) navigate(`/chat/${id}`);
    const saved = await awaitReply(id, content, () => api.sendMessage(id, content));
    if (!saved) setDrafts((all) => ({ ...all, [id]: all[id] || text }));
  };

  const retry = (id) => {
    setNotice('');
    return awaitReply(id, '', () => api.retry(id));
  };

  const rename = async (id, title) => {
    try {
      const session = await api.renameSession(id, title);
      setSessions((all) => all.map((s) => (s.id === id ? session : s)));
      setDetails((all) => (all[id] ? { ...all, [id]: { ...all[id], title: session.title } } : all));
    } catch (error) {
      setNotice(error.message);
    }
  };

  const remove = async (id) => {
    try {
      await api.deleteSession(id);
      setSessions((all) => all.filter((s) => s.id !== id));
      setDetails(withoutKey(id));
      setDrafts(withoutKey(id));
      return true;
    } catch (error) {
      setNotice(error.message);
      return false;
    }
  };

  return {
    phase,
    bootError,
    retryBoot: () => {
      setPhase('loading');
      boot();
    },
    sessions,
    status,
    details,
    pending,
    drafts,
    setDraft: (id, text) => setDrafts(withKey(id, text)),
    notice,
    clearNotice: () => setNotice(''),
    loadSession,
    send,
    retry,
    rename,
    remove,
  };
}
