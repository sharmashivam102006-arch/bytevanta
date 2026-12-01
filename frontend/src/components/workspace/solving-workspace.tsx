"use client";

import { useCallback, useState } from "react";
import { useAuth } from "@/hooks/use-auth";
import { useWorkspaceState } from "@/hooks/use-code-drafts";
import { getStarterTemplate } from "@/lib/starter-templates";
import {
  getLanguageOption,
  type SupportedLanguageId,
} from "@/lib/workspace";
import type { ProblemDetail } from "@/types/api";
import { cn } from "@/lib/utils";
import { CodeEditor } from "./code-editor";
import { CustomInputPanel } from "./custom-input-panel";
import { EditorToolbar } from "./editor-toolbar";
import { OutputPanel } from "./output-panel";
import { ProblemDescription } from "./problem-description";
import { RunSubmitBar } from "./run-submit-bar";

/**
 * Problem-solving workspace (Stage 3A).
 *
 * Layout: problem description on the left, coding workspace on the
 * right (desktop); stacked vertically on mobile. Code drafts are
 * kept per language, so switching languages never discards code —
 * switching back restores that language's draft. Drafts persist in
 * localStorage scoped by user + problem + language (see
 * use-code-drafts); auth tokens are never stored there.
 *
 * No execution exists in Stage 3A: Run and Submit are disabled and
 * the output panel shows an honest empty state.
 */
export function SolvingWorkspace({ problem }: { problem: ProblemDetail }) {
  const { user, loading: authLoading } = useAuth();
  const scope = user?.username ?? "guest";
  const {
    drafts,
    updateDraft,
    resetDraft,
    customInput,
    setCustomInput,
    settings,
    updateSettings,
  } = useWorkspaceState({
    scope,
    slug: problem.slug,
    problem,
    authReady: !authLoading,
  });

  const [languageId, setLanguageId] =
    useState<SupportedLanguageId>("cpp");
  const [expanded, setExpanded] = useState(false);
  // Bumped on reset so the uncontrolled editor remounts with the
  // starter template (see the note in monaco-editor-inner.tsx).
  const [resetNonce, setResetNonce] = useState(0);

  const language = getLanguageOption(languageId);
  const code = drafts[languageId];
  const isModified = code !== getStarterTemplate(languageId, problem);

  const handleCodeChange = useCallback(
    (value: string) => updateDraft(languageId, value),
    [updateDraft, languageId],
  );

  const handleLanguageChange = useCallback((id: SupportedLanguageId) => {
    setLanguageId(id);
  }, []);

  const handleReset = useCallback(() => {
    resetDraft(languageId);
    setResetNonce((current) => current + 1);
  }, [resetDraft, languageId]);

  return (
    <div
      className={cn(
        "grid gap-4 lg:gap-6",
        expanded
          ? "lg:grid-cols-1"
          : "lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]",
      )}
    >
      {!expanded && (
        <div className="min-w-0 lg:sticky lg:top-20 lg:max-h-[calc(100vh-6.5rem)] lg:overflow-y-auto lg:pr-1">
          <ProblemDescription problem={problem} />
        </div>
      )}

      <div className="flex min-w-0 flex-col gap-3">
        <EditorToolbar
          languageId={languageId}
          onLanguageChange={handleLanguageChange}
          fontSize={settings.fontSize}
          onFontSizeChange={(size) => updateSettings({ fontSize: size })}
          theme={settings.theme}
          onThemeChange={(theme) => updateSettings({ theme })}
          tabSize={settings.tabSize}
          onTabSizeChange={(tabSize) => updateSettings({ tabSize })}
          wordWrap={settings.wordWrap}
          onWordWrapChange={(wordWrap) => updateSettings({ wordWrap })}
          expanded={expanded}
          onToggleExpand={() => setExpanded((current) => !current)}
          isModified={isModified}
          onReset={handleReset}
        />

        <div className="overflow-hidden rounded-xl border border-border bg-surface">
          <div
            className={cn(
              "h-[420px] lg:min-h-[360px]",
              expanded ? "lg:h-[68vh]" : "lg:h-[52vh]",
            )}
          >
            <CodeEditor
              key={`${languageId}:${resetNonce}`}
              language={language.monacoLanguage}
              defaultValue={code}
              onChange={handleCodeChange}
              settings={settings}
            />
          </div>
        </div>

        <CustomInputPanel value={customInput} onChange={setCustomInput} />
        <OutputPanel />
        <RunSubmitBar />
      </div>
    </div>
  );
}
