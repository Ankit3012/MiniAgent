export default function Page({ title, intro, error, loading, onRetry, children }) {
  return (
    <div className="page">
      <h1>{title}</h1>
      <p className="muted">{intro}</p>
      {error && (
        <div className="reply-error" role="alert">
          <span>{error}</span>
          <button className="button small" onClick={onRetry}>
            Try again
          </button>
        </div>
      )}
      {loading && <p role="status">Loading…</p>}
      {!error && !loading && children}
    </div>
  );
}
