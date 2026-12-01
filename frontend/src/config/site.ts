/**
 * Centralised, public (NEXT_PUBLIC_*) configuration.
 * Never put secrets here — anything in this file ships to the browser.
 */
export const siteConfig = {
  name: "BYTEVANTA",
  tagline: "Code. Judge. Grow.",
  description:
    "An online coding and algorithm practice platform with automated judging.",
  /** Base URL of the FastAPI backend, e.g. http://localhost:8000 */
  apiBaseUrl:
    process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
} as const;
