import { siteConfig } from "@/config/site";
import type {
  ApiErrorBody,
  AuthResponse,
  Difficulty,
  HealthResponse,
  ProblemDetail,
  ProblemListResponse,
  UserPublic,
} from "@/types/api";

/** Typed error thrown by the API client on non-2xx responses. */
export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

function apiUrl(path: string): string {
  return `${siteConfig.apiBaseUrl.replace(/\/$/, "")}${path}`;
}

async function parseError(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as ApiErrorBody;
    const { detail } = body;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      // FastAPI 422 validation errors: [{ msg, ... }, ...]
      const messages = detail
        .map((entry) => entry.msg ?? entry.message)
        .filter((message): message is string => typeof message === "string");
      if (messages.length > 0) return messages.join("; ");
      return `Request failed with status ${response.status}`;
    }
    return detail.message;
  } catch {
    return `Request failed with status ${response.status}`;
  }
}

/**
 * Minimal typed fetch wrapper. All API calls go through this so the
 * base URL, error handling and auth stay in one place.
 *
 * Auth is an HttpOnly SameSite=Lax cookie (`access_token`) set by the
 * backend — every request sends `credentials: "include"` so the
 * cookie travels cross-origin (localhost:3000 -> localhost:8000).
 * A caller may still override `credentials` explicitly; its value
 * is never silently replaced. Tokens are never stored in
 * localStorage / sessionStorage.
 */
export async function apiFetch<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  const response = await fetch(apiUrl(path), {
    ...init,
    credentials: init.credentials ?? "include",
    headers: { "Content-Type": "application/json", ...init.headers },
  });
  if (!response.ok) {
    throw new ApiError(response.status, await parseError(response));
  }
  return (await response.json()) as T;
}

/** GET /health — backend liveness check. */
export function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  return apiFetch<HealthResponse>("/health", { signal });
}

// ---------------------------------------------------------------------------
// Auth — POST /api/v1/auth/*
// ---------------------------------------------------------------------------

export interface RegisterPayload {
  username: string;
  email: string;
  password: string;
  full_name?: string;
}

export interface LoginPayload {
  identifier: string;
  password: string;
}

/** POST /api/v1/auth/register — 201 { user } + sets the auth cookie. */
export function registerUser(payload: RegisterPayload): Promise<AuthResponse> {
  return apiFetch<AuthResponse>("/api/v1/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

/** POST /api/v1/auth/login — 200 { user } + sets the auth cookie. */
export function loginUser(payload: LoginPayload): Promise<AuthResponse> {
  return apiFetch<AuthResponse>("/api/v1/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

/** POST /api/v1/auth/logout — 200, clears the auth cookie. */
export function logoutUser(): Promise<void> {
  return apiFetch<void>("/api/v1/auth/logout", { method: "POST" });
}

/** GET /api/v1/auth/me — 200 UserPublic, or 401 when logged out. */
export function getCurrentUser(signal?: AbortSignal): Promise<UserPublic> {
  return apiFetch<UserPublic>("/api/v1/auth/me", { signal });
}

// ---------------------------------------------------------------------------
// Problems — GET /api/v1/problems*
// ---------------------------------------------------------------------------

export interface ProblemListParams {
  page?: number;
  page_size?: number;
  difficulty?: Difficulty;
  topic?: string;
  search?: string;
  sort_by?: "title" | "difficulty" | "created_at";
  sort_order?: "asc" | "desc";
}

function buildQuery(params: ProblemListParams): string {
  const query = new URLSearchParams();
  if (params.page !== undefined) query.set("page", String(params.page));
  if (params.page_size !== undefined)
    query.set("page_size", String(params.page_size));
  if (params.difficulty) query.set("difficulty", params.difficulty);
  if (params.topic) query.set("topic", params.topic);
  if (params.search) query.set("search", params.search);
  if (params.sort_by) query.set("sort_by", params.sort_by);
  if (params.sort_order) query.set("sort_order", params.sort_order);
  const text = query.toString();
  return text ? `?${text}` : "";
}

/** GET /api/v1/problems — paginated, filterable problem catalogue. */
export function listProblems(
  params: ProblemListParams = {},
  signal?: AbortSignal,
): Promise<ProblemListResponse> {
  return apiFetch<ProblemListResponse>(
    `/api/v1/problems${buildQuery(params)}`,
    { signal },
  );
}

/** GET /api/v1/problems/{slug} — full problem detail. 404 if unknown. */
export function getProblem(
  slug: string,
  signal?: AbortSignal,
): Promise<ProblemDetail> {
  return apiFetch<ProblemDetail>(
    `/api/v1/problems/${encodeURIComponent(slug)}`,
    { signal },
  );
}
