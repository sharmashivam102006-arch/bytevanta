"use client";

import { useCallback, useEffect, useState } from "react";
import { getStarterTemplate } from "@/lib/starter-templates";
import {
  DEFAULT_EDITOR_SETTINGS,
  EDITOR_THEMES,
  MAX_FONT_SIZE,
  MIN_FONT_SIZE,
  SUPPORTED_LANGUAGES,
  customInputStorageKey,
  draftStorageKey,
  editorSettingsStorageKey,
  type EditorSettings,
  type SupportedLanguageId,
} from "@/lib/workspace";
import type { ProblemDetail } from "@/types/api";

export interface UseWorkspaceStateOptions {
  /** Auth scope for draft keys: the signed-in username, or "guest". */
  scope: string;
  slug: string;
  problem: ProblemDetail;
  /** True once the initial auth check has finished. */
  authReady: boolean;
}

export interface WorkspaceState {
  drafts: Record<SupportedLanguageId, string>;
  updateDraft: (languageId: SupportedLanguageId, code: string) => void;
  /** Restore one language's draft to its starter template. */
  resetDraft: (languageId: SupportedLanguageId) => void;
  customInput: string;
  setCustomInput: (value: string) => void;
  settings: EditorSettings;
  updateSettings: (patch: Partial<EditorSettings>) => void;
  /** True once local drafts have been loaded (if storage is available). */
  hydrated: boolean;
}

function readStored(key: string): string | null {
  try {
    return window.localStorage.getItem(key);
  } catch {
    // Storage unavailable (e.g. private mode) — stay in-memory only.
    return null;
  }
}

function writeStored(key: string, value: string): void {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    // Storage unavailable — the in-memory draft still works.
  }
}

function parseStoredSettings(raw: string | null): Partial<EditorSettings> {
  if (raw === null) return {};
  try {
    const parsed = JSON.parse(raw) as Partial<EditorSettings>;
    if (typeof parsed !== "object" || parsed === null) return {};
    const next: Partial<EditorSettings> = {};
    if (
      typeof parsed.fontSize === "number" &&
      Number.isFinite(parsed.fontSize)
    ) {
      next.fontSize = Math.min(
        MAX_FONT_SIZE,
        Math.max(MIN_FONT_SIZE, Math.round(parsed.fontSize)),
      );
    }
    if (
      typeof parsed.theme === "string" &&
      EDITOR_THEMES.some((theme) => theme.id === parsed.theme)
    ) {
      next.theme = parsed.theme as EditorSettings["theme"];
    }
    if (
      typeof parsed.tabSize === "number" &&
      [2, 4, 8].includes(parsed.tabSize)
    ) {
      next.tabSize = parsed.tabSize;
    }
    if (typeof parsed.wordWrap === "boolean") {
      next.wordWrap = parsed.wordWrap;
    }
    return next;
  } catch {
    return {};
  }
}

/**
 * Owns the workspace's editable state: one code draft per language,
 * the custom stdin, and editor settings.
 *
 * Drafts persist in localStorage, scoped by auth scope + problem
 * slug + language. Only code text, custom input and editor settings
 * are stored — never auth tokens. Hydration waits for the auth check
 * and never overwrites code the user already typed (a draft is only
 * replaced by its stored value while it still equals its template).
 */
export function useWorkspaceState({
  scope,
  slug,
  problem,
  authReady,
}: UseWorkspaceStateOptions): WorkspaceState {
  const [drafts, setDrafts] = useState<Record<SupportedLanguageId, string>>(
    () => ({
      cpp: getStarterTemplate("cpp", problem),
      python: getStarterTemplate("python", problem),
      java: getStarterTemplate("java", problem),
    }),
  );
  const [customInput, setCustomInput] = useState("");
  const [settings, setSettings] =
    useState<EditorSettings>(DEFAULT_EDITOR_SETTINGS);
  const [hydrated, setHydrated] = useState(false);
  const [hydratedKey, setHydratedKey] = useState("");

  // Hydration runs as a render-phase state adjustment (the documented
  // "adjusting state when a prop changes" pattern), not inside an
  // effect: the codebase's lint rules forbid synchronous setState in
  // effect bodies. It runs once per scope+slug, after the auth check
  // has finished, and never overwrites code the user already typed
  // (a draft is only replaced by its stored value while it still
  // equals its starter template).
  const storageKey = `${scope}:${slug}`;
  if (authReady && hydratedKey !== storageKey) {
    setHydratedKey(storageKey);
    setDrafts((current) => {
      const next = { ...current };
      for (const language of SUPPORTED_LANGUAGES) {
        const stored = readStored(
          draftStorageKey(scope, slug, language.id),
        );
        if (
          stored !== null &&
          current[language.id] ===
            getStarterTemplate(language.id, problem)
        ) {
          next[language.id] = stored;
        }
      }
      return next;
    });
    const storedInput = readStored(customInputStorageKey(scope, slug));
    if (storedInput !== null) setCustomInput(storedInput);
    setSettings((current) => ({
      ...current,
      ...parseStoredSettings(readStored(editorSettingsStorageKey())),
    }));
    setHydrated(true);
  }

  useEffect(() => {
    if (!hydrated) return;
    for (const language of SUPPORTED_LANGUAGES) {
      writeStored(
        draftStorageKey(scope, slug, language.id),
        drafts[language.id],
      );
    }
    writeStored(customInputStorageKey(scope, slug), customInput);
  }, [drafts, customInput, hydrated, scope, slug]);

  useEffect(() => {
    if (!hydrated) return;
    writeStored(editorSettingsStorageKey(), JSON.stringify(settings));
  }, [settings, hydrated]);

  const updateDraft = useCallback(
    (languageId: SupportedLanguageId, code: string) => {
      setDrafts((current) =>
        current[languageId] === code
          ? current
          : { ...current, [languageId]: code },
      );
    },
    [],
  );

  const resetDraft = useCallback(
    (languageId: SupportedLanguageId) => {
      setDrafts((current) => ({
        ...current,
        [languageId]: getStarterTemplate(languageId, problem),
      }));
    },
    [problem],
  );

  const updateSettings = useCallback((patch: Partial<EditorSettings>) => {
    setSettings((current) => ({ ...current, ...patch }));
  }, []);

  return {
    drafts,
    updateDraft,
    resetDraft,
    customInput,
    setCustomInput,
    settings,
    updateSettings,
    hydrated,
  };
}
