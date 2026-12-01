import { useAuthContext } from "@/context/auth-context";

/**
 * Access the auth state provided by <AuthProvider>.
 * Throws a clear error when used outside the provider.
 */
export function useAuth() {
  return useAuthContext();
}
