/**
 * Shared API types.
 *
 * Stage 1: HealthResponse.
 * Stage 2: auth (UserPublic) and problem catalogue
 * (ProblemSummary / ProblemDetail) types, matching the backend
 * contract in the Stage 2 brief. No submission / execution types
 * yet — those arrive with Stage 3.
 */

export interface HealthResponse {
  status: "ok";
  service: string;
  version: string;
  database: "ok" | "not-configured" | "error";
  environment: string;
}

export interface ApiErrorBody {
  detail:
    | string
    | { message: string }
    | Array<{ msg?: string; message?: string }>;
}

export type Difficulty = "Easy" | "Medium" | "Hard";

export interface UserPublic {
  id: string;
  username: string;
  email: string;
  full_name: string | null;
  avatar_url: string | null;
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
  last_login_at: string | null;
}

/** POST /auth/register and POST /auth/login both return { user }. */
export interface AuthResponse {
  user: UserPublic;
}

export interface ProblemSummary {
  id: string;
  slug: string;
  title: string;
  difficulty: Difficulty;
  topics: string[];
  time_limit_ms: number;
  memory_limit_mb: number;
  created_at: string;
}

export interface ProblemExample {
  input: string;
  output: string;
  explanation?: string | null;
}

export interface ProblemDetail {
  id: string;
  slug: string;
  title: string;
  description: string;
  difficulty: Difficulty;
  topics: string[];
  constraints: string | null;
  input_format: string | null;
  output_format: string | null;
  examples: ProblemExample[];
  hints: string[] | null;
  time_limit_ms: number;
  memory_limit_mb: number;
  is_published: boolean;
  created_at: string;
  updated_at: string;
}

export interface ProblemListResponse {
  items: ProblemSummary[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
