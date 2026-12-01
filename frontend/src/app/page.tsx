import Link from "next/link";
import { HealthStatus } from "@/components/shared/health-status";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

/**
 * Stage 2 home — auth and the problem catalogue are live; the editor
 * and judging are still planned (Stage 3).
 */
export default function Home() {
  return (
    <div className="mx-auto max-w-5xl space-y-8 px-6 py-12">
      <section className="space-y-4">
        <Badge variant="secondary">Stage 2 — Auth + Problems</Badge>
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          <span className="bytevanta-gradient-text">BYTEVANTA</span>
        </h1>
        <p className="max-w-2xl text-lg text-muted">
          Code. Judge. Grow. An online coding and algorithm practice
          platform with automated judging. Sign up, browse the problem
          catalogue, and read problem statements — the editor and judging
          are still being built.
        </p>
        <div className="flex gap-3">
          <Button asChild>
            <Link href="/problems">Browse problems</Link>
          </Button>
          <Button variant="outline" asChild>
            <Link href="/login">Sign in</Link>
          </Button>
        </div>
        <p className="text-sm text-muted">
          C++17 and Python 3 · Monaco editor · Hidden-test evaluation ·
          Progress tracking — planned, not yet implemented.
        </p>
      </section>

      <HealthStatus />

      <section className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader>
            <CardTitle>Auth — live</CardTitle>
            <CardDescription>Register, sign in, sign out</CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-muted">
            Cookie-based sessions (HttpOnly, SameSite=Lax). No tokens are
            stored in the browser.
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Problems — live</CardTitle>
            <CardDescription>Search, filter, sort, read</CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-muted">
            Browse the catalogue by difficulty and topic, and read full
            problem statements with examples and hints.
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Execution — planned</CardTitle>
            <CardDescription>Self-hosted Judge0 CE</CardDescription>
          </CardHeader>
          <CardContent className="text-sm text-muted">
            No code execution exists yet. User code will only ever run in
            an isolated execution environment, never on the API server.
          </CardContent>
        </Card>
      </section>
    </div>
  );
}
