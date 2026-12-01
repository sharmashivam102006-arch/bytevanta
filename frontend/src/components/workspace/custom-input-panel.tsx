"use client";

import { Eraser } from "lucide-react";
import { Button } from "@/components/ui/button";

interface CustomInputPanelProps {
  value: string;
  onChange: (value: string) => void;
}

/**
 * Editable stdin for the workspace. Input only — there is no
 * execution engine in Stage 3A, so this panel prepares input for a
 * future run; it never executes anything.
 */
export function CustomInputPanel({ value, onChange }: CustomInputPanelProps) {
  return (
    <section
      aria-label="Custom input"
      className="rounded-xl border border-border bg-surface p-3"
    >
      <div className="mb-2 flex items-center justify-between gap-2">
        <label
          htmlFor="workspace-custom-input"
          className="text-sm font-medium"
        >
          Custom input (stdin)
        </label>
        <Button
          type="button"
          variant="ghost"
          size="sm"
          disabled={value.length === 0}
          title={value.length === 0 ? "Input is already empty" : "Clear input"}
          onClick={() => onChange("")}
        >
          <Eraser aria-hidden />
          Clear
        </Button>
      </div>
      <textarea
        id="workspace-custom-input"
        value={value}
        onChange={(event) => onChange(event.target.value)}
        rows={4}
        spellCheck={false}
        placeholder={"Enter custom input here, e.g.\n4\n2 7 11 15\n9"}
        className="w-full resize-y rounded-md border border-border bg-elevated p-3 font-mono text-sm text-foreground placeholder:text-muted focus-visible:outline-2 focus-visible:outline-primary"
      />
      <p className="mt-2 text-xs text-muted">
        This input is saved with your draft and will be used when you run
        your code — execution arrives in a future BYTEVANTA update.
      </p>
    </section>
  );
}
