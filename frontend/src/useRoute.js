import { useSyncExternalStore } from 'react';

function subscribe(onChange) {
  window.addEventListener('hashchange', onChange);
  return () => window.removeEventListener('hashchange', onChange);
}

// Routes: #/ (new chat), #/chat/<id>, #/usage, #/tools
export function useRoute() {
  const hash = useSyncExternalStore(subscribe, () => window.location.hash);
  const [, view = '', id = ''] = hash.split('/');
  if (view === 'chat' && id) return { view, id };
  return { view: ['usage', 'tools'].includes(view) ? view : 'chat', id: null };
}

export function navigate(path) {
  window.location.hash = path;
}
