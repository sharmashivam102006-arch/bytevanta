"use client";

import dynamic from "next/dynamic";
import type { MonacoEditorInnerProps } from "./monaco-editor-inner";
import { EditorLoadingState } from "./editor-loading-state";

/**
 * Client-side-only entry point for Monaco.
 *
 * Per the bundled Next.js 16 docs (lazy-loading guide), `ssr: false`
 * is only valid in a Client Component — this file is one, and the
 * problem detail page that renders it is too. The editor chunk (and
 * the whole monaco-editor bundle) is therefore only ever loaded in
 * the browser, never during server rendering or `next build`.
 */
const MonacoEditorInner = dynamic(
  () =>
    import("./monaco-editor-inner").then(
      (module) => module.MonacoEditorInner,
    ),
  { ssr: false, loading: () => <EditorLoadingState /> },
);

/**
 * Single Monaco instance for the workspace. Exactly one
 * <CodeEditor> is mounted per problem page.
 *
 * The editor is uncontrolled (see monaco-editor-inner.tsx): the
 * parent remounts it — via a `key` change — whenever the content
 * must be replaced from outside (language switch, reset). Typing
 * never goes through a controlled `value` prop.
 */
export function CodeEditor(props: MonacoEditorInnerProps) {
  return (
    <div className="h-full w-full min-h-0">
      <MonacoEditorInner {...props} />
    </div>
  );
}
