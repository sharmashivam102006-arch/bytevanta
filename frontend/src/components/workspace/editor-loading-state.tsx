/**
 * Placeholder shown while the Monaco editor chunk loads. Kept in its
 * own module (no Monaco imports) so it can be used by both the
 * dynamic-import loading state and the editor's own `loading` prop
 * without pulling the editor into a server bundle.
 */
export function EditorLoadingState() {
  return (
    <div
      className="flex h-full flex-col items-center justify-center gap-3 bg-surface p-6"
      role="status"
      aria-label="Loading code editor"
    >
      <div className="h-4 w-48 animate-pulse rounded bg-elevated" />
      <div className="h-4 w-64 max-w-full animate-pulse rounded bg-elevated" />
      <p className="text-sm text-muted">Loading code editor…</p>
    </div>
  );
}
