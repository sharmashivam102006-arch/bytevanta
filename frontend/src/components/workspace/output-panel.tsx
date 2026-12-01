import { Info } from "lucide-react";

function OutputSection({
  title,
  emptyText,
}: {
  title: string;
  emptyText: string;
}) {
  return (
    <div className="rounded-md border border-border bg-elevated p-3">
      <h3 className="mb-1 text-xs font-semibold tracking-wide text-muted uppercase">
        {title}
      </h3>
      <p className="font-mono text-sm text-muted">{emptyText}</p>
    </div>
  );
}

/**
 * Output panel. Stage 3A has no execution engine, so every section
 * shows an honest empty state — output is never fabricated.
 */
export function OutputPanel() {
  return (
    <section
      aria-label="Program output"
      className="space-y-3 rounded-xl border border-border bg-surface p-3"
    >
      <div className="flex items-start gap-2">
        <Info className="mt-0.5 size-4 shrink-0 text-secondary" aria-hidden />
        <p className="text-sm text-muted">
          Code execution will be available in a future BYTEVANTA update.
          Nothing has been run, so there is no output yet.
        </p>
      </div>
      <div className="grid gap-3 md:grid-cols-3">
        <OutputSection
          title="Program output"
          emptyText="No output yet — run your code once execution is available."
        />
        <OutputSection
          title="Compilation errors"
          emptyText="No compilation errors — nothing has been compiled."
        />
        <OutputSection
          title="Execution status"
          emptyText="Not run."
        />
      </div>
    </section>
  );
}
