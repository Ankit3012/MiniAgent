import { Pencil, Trash2 } from 'lucide-react';
import { useState } from 'react';

export default function SessionItem({ session, active, onOpen, onRename, onDelete }) {
  const [mode, setMode] = useState('view');
  const [title, setTitle] = useState('');

  if (mode === 'rename') {
    const save = () => {
      setMode('view');
      const next = title.trim();
      if (next && next !== session.title) onRename(session.id, next);
    };
    return (
      <li className="session">
        <input
          autoFocus
          aria-label="Chat name"
          maxLength={80}
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          onBlur={save}
          onKeyDown={(event) => {
            if (event.key === 'Enter') event.currentTarget.blur();
            if (event.key === 'Escape') setMode('view');
          }}
        />
      </li>
    );
  }

  if (mode === 'delete') {
    return (
      <li className="session confirm">
        <span>Delete this chat?</span>
        <button autoFocus className="button small danger" onClick={() => onDelete(session.id).then(() => setMode('view'))}>
          Delete
        </button>
        <button className="button small" onClick={() => setMode('view')}>
          Cancel
        </button>
      </li>
    );
  }

  return (
    <li className="session">
      <a href={`#/chat/${session.id}`} title={session.title} aria-current={active ? 'page' : undefined} onClick={onOpen}>
        {session.title}
      </a>
      <button
        className="icon-button"
        aria-label={`Rename ${session.title}`}
        onClick={() => {
          setTitle(session.title);
          setMode('rename');
        }}
      >
        <Pencil size={14} />
      </button>
      <button className="icon-button" aria-label={`Delete ${session.title}`} onClick={() => setMode('delete')}>
        <Trash2 size={14} />
      </button>
    </li>
  );
}
