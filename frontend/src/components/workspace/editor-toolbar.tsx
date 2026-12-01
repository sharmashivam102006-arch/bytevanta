"use client";

import { useState } from "react";
import { Maximize2, Minimize2, RotateCcw, WrapText } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  EDITOR_THEMES,
  MAX_FONT_SIZE,
  MIN_FONT_SIZE,
  type EditorThemeId,
  type SupportedLanguageId,
} from "@/lib/workspace";
import { LanguageSelector } from "./language-selector";

interface EditorToolbarProps {
  languageId: SupportedLanguageId;
  onLanguageChange: (languageId: SupportedLanguageId) => void;
  fontSize: number;
  onFontSizeChange: (size: number) => void;
  theme: EditorThemeId;
  onThemeChange: (theme: EditorThemeId) => void;
  tabSize: number;
  onTabSizeChange: (size: number) => void;
  wordWrap: boolean;
  onWordWrapChange: (wrap: boolean) => void;
  expanded: boolean;
  onToggleExpand: () => void;
  /** True when the current draft differs from its starter template. */
  isModified: boolean;
  onReset: () => void;
}

/**
 * Workspace toolbar: language, font size, theme, tab size, word
 * wrap, reset and expand. Reset is a two-step inline confirmation —
 * it never discards modified code without the user confirming.
 */
export function EditorToolbar({
  languageId,
  onLanguageChange,
  fontSize,
  onFontSizeChange,
  theme,
  onThemeChange,
  tabSize,
  onTabSizeChange,
  wordWrap,
  onWordWrapChange,
  expanded,
  onToggleExpand,
  isModified,
  onReset,
}: EditorToolbarProps) {
  const [confirmingReset, setConfirmingReset] = useState(false);

  function handleResetClick() {
    if (!isModified) return;
    setConfirmingReset(true);
  }

  function handleConfirmReset() {
    setConfirmingReset(false);
    onReset();
  }

  return (
    <div className="flex flex-wrap items-center gap-2 rounded-xl border border-border bg-surface p-2">
      <LanguageSelector value={languageId} onChange={onLanguageChange} />

      <div
        className="flex items-center gap-1"
        role="group"
        aria-label="Font size"
      >
        <Button
          type="button"
          variant="outline"
          size="sm"
          aria-label="Decrease font size"
          disabled={fontSize <= MIN_FONT_SIZE}
          onClick={() => onFontSizeChange(fontSize - 1)}
        >
          A−
        </Button>
        <span
          className="w-10 text-center text-sm tabular-nums text-muted"
          aria-label={`Current font size ${fontSize} pixels`}
        >
          {fontSize}px
        </span>
        <Button
          type="button"
          variant="outline"
          size="sm"
          aria-label="Increase font size"
          disabled={fontSize >= MAX_FONT_SIZE}
          onClick={() => onFontSizeChange(fontSize + 1)}
        >
          A+
        </Button>
      </div>

      <div className="flex items-center gap-2">
        <label
          htmlFor="workspace-theme"
          className="whitespace-nowrap text-xs font-medium text-muted"
        >
          Theme
        </label>
        <select
          id="workspace-theme"
          value={theme}
          onChange={(event) =>
            onThemeChange(event.target.value as EditorThemeId)
          }
          className="h-9 rounded-md border border-border bg-elevated px-2 text-sm font-medium text-foreground focus-visible:outline-2 focus-visible:outline-primary"
        >
          {EDITOR_THEMES.map((option) => (
            <option key={option.id} value={option.id}>
              {option.label}
            </option>
          ))}
        </select>
      </div>

      <div className="flex items-center gap-2">
        <label
          htmlFor="workspace-tab-size"
          className="whitespace-nowrap text-xs font-medium text-muted"
        >
          Tab size
        </label>
        <select
          id="workspace-tab-size"
          value={tabSize}
          onChange={(event) => onTabSizeChange(Number(event.target.value))}
          className="h-9 rounded-md border border-border bg-elevated px-2 text-sm font-medium text-foreground focus-visible:outline-2 focus-visible:outline-primary"
        >
          {[2, 4, 8].map((size) => (
            <option key={size} value={size}>
              {size}
            </option>
          ))}
        </select>
      </div>

      <Button
        type="button"
        variant={wordWrap ? "default" : "outline"}
        size="sm"
        aria-pressed={wordWrap}
        title="Toggle word wrap"
        onClick={() => onWordWrapChange(!wordWrap)}
      >
        <WrapText aria-hidden />
        Wrap
      </Button>

      <div className="ms-auto flex items-center gap-2">
        {confirmingReset ? (
          <span
            className="flex flex-wrap items-center gap-2 text-xs"
            role="alert"
          >
            <span className="text-muted">
              Reset code? Your changes for this language will be discarded.
            </span>
            <Button
              type="button"
              variant="default"
              size="sm"
              onClick={handleConfirmReset}
            >
              Reset
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={() => setConfirmingReset(false)}
            >
              Cancel
            </Button>
          </span>
        ) : (
          <Button
            type="button"
            variant="outline"
            size="sm"
            disabled={!isModified}
            title={
              isModified
                ? "Reset code to the starter template"
                : "Code already matches the starter template"
            }
            onClick={handleResetClick}
          >
            <RotateCcw aria-hidden />
            Reset
          </Button>
        )}
        <Button
          type="button"
          variant="outline"
          size="sm"
          aria-label={expanded ? "Restore normal layout" : "Expand editor"}
          aria-pressed={expanded}
          title={expanded ? "Restore normal layout" : "Expand editor"}
          onClick={onToggleExpand}
        >
          {expanded ? (
            <Minimize2 aria-hidden />
          ) : (
            <Maximize2 aria-hidden />
          )}
          <span className="hidden sm:inline">
            {expanded ? "Restore" : "Expand"}
          </span>
        </Button>
      </div>
    </div>
  );
}
