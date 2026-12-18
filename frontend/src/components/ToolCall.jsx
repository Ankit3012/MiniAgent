import { CircleAlert, CircleCheck } from 'lucide-react';
import { prettyResult } from '../format.js';

export default function ToolCall({ call, children }) {
  const Icon = call.is_error ? CircleAlert : CircleCheck;
  return (
    <details className={`tool-call ${call.is_error ? 'failed' : ''}`}>
      <summary>
        <Icon size={16} aria-hidden="true" />
        <code>{call.name}</code>
        <span className="muted">
          {call.is_error ? 'failed' : 'ran'} in {call.duration_ms} ms
        </span>
        {children}
      </summary>
      <h4>Input</h4>
      <pre>{JSON.stringify(call.arguments, null, 2)}</pre>
      <h4>{call.is_error ? 'Error' : 'Result'}</h4>
      <pre>{prettyResult(call.result)}</pre>
    </details>
  );
}
