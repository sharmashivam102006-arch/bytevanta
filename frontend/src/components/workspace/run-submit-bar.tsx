import { Play, Send } from "lucide-react";
import { Button } from "@/components/ui/button";

/**
 * Run and Submit controls. The execution backend does not exist yet
 * (Stage 3A), so both buttons are disabled and the reason is shown
 * in plain text next to them. They trigger nothing, call no API,
 * and never imply that execution works.
 */
export function RunSubmitBar() {
  return (
    <div className="flex flex-wrap items-center gap-3 rounded-xl border border-border bg-surface p-3">
      <Button
        type="button"
        variant="secondary"
        disabled
        title="Code execution will be available in a future BYTEVANTA update"
      >
        <Play aria-hidden />
        Run
      </Button>
      <Button
        type="button"
        disabled
        title="Code execution will be available in a future BYTEVANTA update"
      >
        <Send aria-hidden />
        Submit
      </Button>
      <p className="text-sm text-muted">
        Code execution will be available in a future BYTEVANTA update.
      </p>
    </div>
  );
}
