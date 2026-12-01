/**
 * Problem-solving workspace — shared types, constants and storage keys.
 *
 * Stage 3A: Monaco editor + workspace. No execution types here — those
 * arrive with the judging pipeline in a later Stage 3 milestone.
 */

export type SupportedLanguageId = "cpp" | "python" | "java";

export interface LanguageOption {
  id: SupportedLanguageId;
  /** Display label, e.g. "C++17". */
  label: string;
  /** Monaco language identifier. */
  monacoLanguage: string;
  /** Short name used in file / draft contexts. */
  fileExtension: string;
}

export const SUPPORTED_LANGUAGES: LanguageOption[] = [
  { id: "cpp", label: "C++17", monacoLanguage: "cpp", fileExtension: "cpp" },
  {
    id: "python",
    label: "Python 3",
    monacoLanguage: "python",
    fileExtension: "py",
  },
  { id: "java", label: "Java 17", monacoLanguage: "java", fileExtension: "java" },
];

export function getLanguageOption(
  id: SupportedLanguageId,
): LanguageOption {
  return (
    SUPPORTED_LANGUAGES.find((option) => option.id === id) ??
    SUPPORTED_LANGUAGES[0]
  );
}

export function isSupportedLanguageId(
  value: string,
): value is SupportedLanguageId {
  return SUPPORTED_LANGUAGES.some((option) => option.id === value);
}

/** Monaco theme identifiers offered in the workspace. */
export type EditorThemeId = "vs-dark" | "light" | "hc-black";

export const EDITOR_THEMES: { id: EditorThemeId; label: string }[] = [
  { id: "vs-dark", label: "Dark" },
  { id: "light", label: "Light" },
  { id: "hc-black", label: "High contrast" },
];

export interface EditorSettings {
  fontSize: number;
  theme: EditorThemeId;
  tabSize: number;
  wordWrap: boolean;
}

export const MIN_FONT_SIZE = 12;
export const MAX_FONT_SIZE = 20;
export const DEFAULT_FONT_SIZE = 14;

export const DEFAULT_EDITOR_SETTINGS: EditorSettings = {
  fontSize: DEFAULT_FONT_SIZE,
  theme: "vs-dark",
  tabSize: 4,
  wordWrap: false,
};

/**
 * Draft storage keys.
 *
 * Drafts are scoped by auth scope (the signed-in username, or
 * "guest"), problem slug and language, so one user's C++ draft for
 * problem A never leaks into another user's Python draft for
 * problem B. Auth tokens are NEVER stored here — only code text,
 * custom input and editor settings.
 */
const DRAFT_KEY_PREFIX = "bytevanta:workspace-draft:v1";
const CUSTOM_INPUT_KEY_PREFIX = "bytevanta:workspace-input:v1";
const SETTINGS_KEY = "bytevanta:editor-settings:v1";

export function draftStorageKey(
  scope: string,
  slug: string,
  languageId: SupportedLanguageId,
): string {
  return `${DRAFT_KEY_PREFIX}:${scope}:${slug}:${languageId}`;
}

export function customInputStorageKey(scope: string, slug: string): string {
  return `${CUSTOM_INPUT_KEY_PREFIX}:${scope}:${slug}`;
}

export function editorSettingsStorageKey(): string {
  return SETTINGS_KEY;
}
