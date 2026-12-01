"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { Code2, LogOut } from "lucide-react";
import { siteConfig } from "@/config/site";
import { useAuth } from "@/hooks/use-auth";
import { Button } from "@/components/ui/button";

/**
 * Application shell header — auth-aware.
 * Logged out: Login + Register buttons. Logged in: the username as
 * a plain span (there is no profile page yet, so it is deliberately
 * not a link) plus a Logout button.
 */
export function SiteHeader() {
  const router = useRouter();
  const { user, loading, logout } = useAuth();

  async function handleLogout() {
    await logout();
    router.push("/");
  }

  return (
    <header className="border-b border-border bg-background">
      <div className="mx-auto flex h-14 max-w-5xl items-center gap-1 px-4 sm:gap-2 sm:px-6">
        <Link href="/" className="flex items-center gap-2">
          <Code2 className="size-5 text-primary" aria-hidden />
          <span className="text-base font-bold tracking-tight">
            {siteConfig.name}
          </span>
        </Link>
        <span className="ml-2 hidden rounded-full border border-border px-2 py-0.5 text-xs text-muted sm:inline">
          Stage 3A
        </span>
        <nav className="ml-2 flex items-center gap-1 sm:ml-4" aria-label="Main">
          <Button variant="ghost" size="sm" asChild>
            <Link href="/problems">Problems</Link>
          </Button>
        </nav>

        <div className="ml-auto flex items-center gap-1 sm:gap-2">
          {loading ? null : user ? (
            <>
              <span
                className="hidden text-sm text-muted sm:inline"
                title="Signed in"
              >
                {user.username}
              </span>
              <Button variant="outline" size="sm" onClick={handleLogout}>
                <LogOut aria-hidden />
                Logout
              </Button>
            </>
          ) : (
            <>
              <Button variant="ghost" size="sm" className="px-2 sm:px-3" asChild>
                <Link href="/login">Login</Link>
              </Button>
              <Button size="sm" className="px-2 sm:px-3" asChild>
                <Link href="/register">Register</Link>
              </Button>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
