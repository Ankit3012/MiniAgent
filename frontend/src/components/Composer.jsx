import { ArrowUp } from 'lucide-react';

export default function Composer({ value, onChange, onSend, busy }) {
  const canSend = !busy && value.trim() !== '';
  const submit = () => canSend && onSend(value);
  return (
    <form
      className="composer"
      onSubmit={(event) => {
        event.preventDefault();
        submit();
      }}
    >
      <textarea
        autoFocus
        aria-label="Message"
        placeholder="Message MiniAgent"
        rows={1}
        maxLength={8000}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
            event.preventDefault();
            submit();
          }
        }}
      />
      <button className="send" aria-label="Send" disabled={!canSend}>
        <ArrowUp size={18} />
      </button>
    </form>
  );
}
