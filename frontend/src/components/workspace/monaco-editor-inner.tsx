"use client";

import { useEffect, useRef, useState } from "react";
import Editor, { loader } from "@monaco-editor/react";
import * as monaco from "monaco-editor";
import type { editor } from "monaco-editor";
import { Button } from "@/components/ui/button";
import type { EditorSettings } from "@/lib/workspace";
import { EditorLoadingState } from "./editor-loading-state";

/**
 * The real Monaco editor. This module is only ever imported through
 * `next/dynamic` with `ssr: false` (see code-editor.tsx), so the
 * `monaco-editor` import — and the loader config below — only run in
 * the browser.
 *
 * The editor is bundled locally: `loader.config({ monaco })` hands
 * @monaco-editor/react the installed monaco-editor instance instead
 * of fetching it from a CDN. Syntax highlighting for C++, Python and
 * Java uses Monaco's built-in tokenizers, which run on the main
 * thread; no language-server workers are needed for these three
 * languages.
 *
 * The config MUST run at module scope, not in a useEffect: the
 * <Editor> component calls loader.init() during its first render,
 * and if no monaco instance is configured yet, init() falls back to
 * injecting the CDN loader script — which fails outright when the
 * CDN is unreachable and leaves the editor in its error state.
 *
 * Workers: Monaco 0.58 requires MonacoEnvironment.getWorker(Url) and
 * otherwise falls back to a blob worker that imports the bundled
 * worker main with a `#label` fragment — an import a blob worker
 * cannot resolve under Turbopack, so the editor worker fails to load
 * (uncaught console errors; editing still works, but noisy). The
 * getWorker below hands Monaco a real module worker built from the
 * installed editor.worker.js instead. Only the editor worker is
 * needed: C++, Python and Java get syntax highlighting from
 * Monaco's main-thread tokenizers, not from language workers.
 */
// `MonacoEnvironment` is already declared globally by monaco-editor's
// own types (Environment.getWorker), so no declaration is needed here.
globalThis.MonacoEnvironment = {
  // One worker serves every label: only the editor worker is needed.
  // The path must be relative: Turbopack cannot resolve a bare
  // package specifier inside `new URL()` ("Module not found"), but
  // it does bundle relative `new URL(..., import.meta.url)` worker
  // entries. The worker file's own relative imports are bundled
  // with it.
  getWorker() {
    return new Worker(
      new URL(
        "../../../node_modules/monaco-editor/esm/vs/editor/editor.worker.js",
        import.meta.url,
      ),
      { type: "module" },
    );
  },
};

loader.config({ monaco });

export interface MonacoEditorInnerProps {
  /** Monaco language identifier, e.g. "cpp". */
  language: string;
  /**
   * Initial content only. The editor is deliberately UNCONTROLLED:
   * the value is read back through onChange, but the parent never
   * pushes a new `value` prop on every keystroke. A fully controlled
   * Monaco loses fast keystrokes: if the user types ahead of React
   * state, the library's value-sync effect overwrites the model
   * with the stale prop and silently drops characters. External
   * content changes (language switch, reset) remount the editor via
   * a `key` change in the parent instead — see code-editor.tsx.
   */
  defaultValue: string;
  onChange: (value: string) => void;
  settings: EditorSettings;
}

/** How long to wait for Monaco to mount before showing the error state. */
const MOUNT_TIMEOUT_MS = 15000;

export function MonacoEditorInner({
  language,
  defaultValue,
  onChange,
  settings,
}: MonacoEditorInnerProps) {
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  const mountedRef = useRef(false);

  useEffect(() => {
    mountedRef.current = false;
    const timer = window.setTimeout(() => {
      if (!mountedRef.current) setFailed(true);
    }, MOUNT_TIMEOUT_MS);
    return () => window.clearTimeout(timer);
  }, [attempt]);

  if (failed) {
    return (
      <div
        className="flex h-full flex-col items-center justify-center gap-3 bg-surface p-6 text-center"
        role="alert"
      >
        <p className="font-semibold">The code editor failed to load</p>
        <p className="max-w-md text-sm text-muted">
          Monaco did not initialise. Check your connection and try again —
          your code is saved in the workspace and is not lost.
        </p>
        <Button
          type="button"
          variant="outline"
          size="sm"
          onClick={() => {
            setFailed(false);
            setAttempt((current) => current + 1);
          }}
        >
          Retry loading the editor
        </Button>
      </div>
    );
  }

  const options: editor.IStandaloneEditorConstructionOptions = {
    fontSize: settings.fontSize,
    tabSize: settings.tabSize,
    wordWrap: settings.wordWrap ? "on" : "off",
    minimap: { enabled: false },
    lineNumbers: "on",
    automaticLayout: true,
    scrollBeyondLastLine: false,
    smoothScrolling: true,
    padding: { top: 12 },
    renderLineHighlight: "line",
    fontFamily:
      "var(--font-geist-mono), ui-monospace, SFMono-Regular, Menlo, monospace",
    scrollbar: { verticalScrollbarSize: 10, horizontalScrollbarSize: 10 },
  };

  return (
    <Editor
      key={attempt}
      height="100%"
      language={language}
      defaultValue={defaultValue}
      theme={settings.theme}
      options={options}
      loading={<EditorLoadingState />}
      onChange={(nextValue) => onChange(nextValue ?? "")}
      onMount={() => {
        mountedRef.current = true;
      }}
    />
  );
}
