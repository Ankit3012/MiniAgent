async function request(method, path, body) {
  let response;
  try {
    response = await fetch(`/api${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error('Could not reach the MiniAgent server. Check that the backend is running.');
  }
  if (response.status === 204) return null;
  const data = await response.json().catch(() => null);
  if (response.ok && data !== null) return data;
  const error = new Error(
    data?.error?.message ?? 'The MiniAgent server did not answer. Check that the backend is running.',
  );
  error.code = data?.error?.code;
  throw error;
}

export const api = {
  startGuest: () => request('POST', '/guest'),
  status: () => request('GET', '/status'),
  usage: () => request('GET', '/usage'),
  toolCalls: () => request('GET', '/tool-calls'),
  listSessions: () => request('GET', '/sessions'),
  createSession: () => request('POST', '/sessions'),
  getSession: (id) => request('GET', `/sessions/${id}`),
  renameSession: (id, title) => request('PATCH', `/sessions/${id}`, { title }),
  deleteSession: (id) => request('DELETE', `/sessions/${id}`),
  sendMessage: (id, content) => request('POST', `/sessions/${id}/messages`, { content }),
  retry: (id) => request('POST', `/sessions/${id}/retry`),
};
