"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import {
  ApiError,
  getCurrentUser,
  loginUser,
  logoutUser,
  registerUser,
  type LoginPayload,
  type RegisterPayload,
} from "@/lib/api";
import type { UserPublic } from "@/types/api";

export interface AuthContextValue {
  /** Null when logged out; undefined while the first /me check runs. */
  user: UserPublic | null;
  /** True only while the initial session check is in flight. */
  loading: boolean;
  login: (payload: LoginPayload) => Promise<UserPublic>;
  register: (payload: RegisterPayload) => Promise<UserPublic>;
  logout: () => Promise<void>;
  /** Re-fetch GET /auth/me and update the stored user. */
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserPublic | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    try {
      setUser(await getCurrentUser());
    } catch (error) {
      // 401 means "not logged in" — a normal state, not an error.
      if (error instanceof ApiError && error.status === 401) {
        setUser(null);
        return;
      }
      throw error;
    }
  }, []);

  // Initial session check on mount. The fetch is inlined here (rather
  // than calling refresh()) so no setState runs synchronously in the
  // effect body; state only changes in the promise callbacks.
  // `loading` starts true via useState. A 401 simply means logged out.
  useEffect(() => {
    let cancelled = false;
    getCurrentUser()
      .then((currentUser) => {
        if (!cancelled) setUser(currentUser);
      })
      .catch(() => {
        // 401 (logged out) or backend unreachable: stay logged out
        // rather than surfacing a blocking error.
        if (!cancelled) setUser(null);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (payload: LoginPayload) => {
    const { user: nextUser } = await loginUser(payload);
    setUser(nextUser);
    return nextUser;
  }, []);

  const register = useCallback(async (payload: RegisterPayload) => {
    const { user: nextUser } = await registerUser(payload);
    setUser(nextUser);
    return nextUser;
  }, []);

  const logout = useCallback(async () => {
    try {
      await logoutUser();
    } finally {
      // Clear local state even if the request fails (e.g. backend
      // down) — the cookie is HttpOnly, so the server is the source
      // of truth on the next /me check.
      setUser(null);
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ user, loading, login, register, logout, refresh }),
    [user, loading, login, register, logout, refresh],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuthContext(): AuthContextValue {
  const context = useContext(AuthContext);
  if (context === null) {
    throw new Error("useAuth must be used inside <AuthProvider>");
  }
  return context;
}
