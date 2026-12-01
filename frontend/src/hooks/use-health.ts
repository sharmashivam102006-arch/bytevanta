import { useEffect, useState } from "react";
import { ApiError, getHealth } from "@/lib/api";
import type { HealthResponse } from "@/types/api";

export type HealthState =
  | { status: "checking" }
  | { status: "ok"; data: HealthResponse }
  | { status: "unavailable"; message: string };

/**
 * Checks backend connectivity once on mount.
 * "unavailable" is an honest state — it means the backend is not
 * running or not reachable, never a faked "connected".
 */
export function useHealth(): HealthState {
  const [state, setState] = useState<HealthState>({ status: "checking" });

  useEffect(() => {
    const controller = new AbortController();
    getHealth(controller.signal)
      .then((data) => setState({ status: "ok", data }))
      .catch((error: unknown) => {
        if (error instanceof DOMException && error.name === "AbortError") {
          return;
        }
        setState({
          status: "unavailable",
          message:
            error instanceof ApiError
              ? error.message
              : "Backend is not reachable. Start it with `uvicorn app.main:app --reload` (see README).",
        });
      });
    return () => controller.abort();
  }, []);

  return state;
}
