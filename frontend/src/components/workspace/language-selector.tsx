import {
  SUPPORTED_LANGUAGES,
  type SupportedLanguageId,
} from "@/lib/workspace";

interface LanguageSelectorProps {
  value: SupportedLanguageId;
  onChange: (languageId: SupportedLanguageId) => void;
  id?: string;
}

/**
 * Language picker for the workspace. A native select is used on
 * purpose: it is keyboard-accessible, works without JavaScript
 * widgets, and stays usable at every viewport width.
 */
export function LanguageSelector({
  value,
  onChange,
  id = "workspace-language",
}: LanguageSelectorProps) {
  return (
    <div className="flex items-center gap-2">
      <label
        htmlFor={id}
        className="whitespace-nowrap text-xs font-medium text-muted"
      >
        Language
      </label>
      <select
        id={id}
        value={value}
        onChange={(event) =>
          onChange(event.target.value as SupportedLanguageId)
        }
        className="h-9 rounded-md border border-border bg-elevated px-2 text-sm font-medium text-foreground focus-visible:outline-2 focus-visible:outline-primary"
      >
        {SUPPORTED_LANGUAGES.map((language) => (
          <option key={language.id} value={language.id}>
            {language.label}
          </option>
        ))}
      </select>
    </div>
  );
}
