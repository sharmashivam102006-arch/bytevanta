"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ApiError, getProblem } from "@/lib/api";
import type { ProblemDetail } from "@/types/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { SolvingWorkspace } from "@/components/workspace/solving-workspace";

/**
 * Client component, not a server component: the detail is fetched in
 * the browser after mount, so `npm run build` never touches the
 * backend and cannot fail when it is down. The Suspense boundary is
 * required by Next.js 16 (cacheComponents is enabled) because
 * useParams on a dynamic route suspends during prerendering.
 */
function ProblemDetailContent() {
  const params = useParams<{ slug: string }>();
  // Keyed by slug so navigating between problems remounts with a
  // fresh loading state — no synchronous setState in an effect.
  return <ProblemDetailInner key={params.slug} slug={params.slug} />;
}

function ProblemDetailInner({ slug }: { slug: string }) {
  const [problem, setProblem] = useState<ProblemDetail | null>(null);
  const [notFound, setNotFound] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    getProblem(slug, controller.signal)
      .then((detail) => setProblem(detail))
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        if (err instanceof ApiError && err.status === 404) {
          setNotFound(true);
          return;
        }
        setError(
          err instanceof ApiError
            ? err.message
            : "Could not load this problem. Check that the backend is running.",
        );
      })
      .finally(() => setLoading(false));
    return () => controller.abort();
  }, [slug]);

  if (loading) {
    return (
      <div className="space-y-4" aria-label="Loading problem">
        <div className="h-9 w-2/3 animate-pulse rounded-md bg-surface" />
        <div className="h-5 w-1/3 animate-pulse rounded-md bg-surface" />
        <div className="h-64 animate-pulse rounded-xl border border-border bg-surface" />
      </div>
    );
  }

  if (notFound) {
    return (
      <Card>
        <CardContent className="space-y-3 p-6 text-center">
          <p className="font-semibold">Problem not found</p>
          <p className="text-sm text-muted">
            No published problem exists with the slug “{slug}”. It may have
            been renamed or unpublished.
          </p>
          <Button asChild>
            <Link href="/problems">Back to problems</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  if (error || !problem) {
    return (
      <Card>
        <CardContent className="space-y-3 p-6 text-center">
          <p className="text-sm text-red-400" role="alert">
            {error ?? "Could not load this problem."}
          </p>
          <Button asChild variant="outline">
            <Link href="/problems">Back to problems</Link>
          </Button>
        </CardContent>
      </Card>
    );
  }

  return <SolvingWorkspace problem={problem} />;
}

export default function ProblemDetailPage() {
  return (
    <div className="mx-auto max-w-[1600px] px-4 py-6 lg:px-6">
      <Suspense
        fallback={
          <div className="space-y-4" aria-label="Loading problem">
            <div className="h-9 w-2/3 animate-pulse rounded-md bg-surface" />
            <div className="h-64 animate-pulse rounded-xl border border-border bg-surface" />
          </div>
        }
      >
        <ProblemDetailContent />
      </Suspense>
    </div>
  );
}
