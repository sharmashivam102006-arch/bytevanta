"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ApiError, listProblems } from "@/lib/api";
import type {
  Difficulty,
  ProblemListResponse,
  ProblemSummary,
} from "@/types/api";
import { Badge, type badgeVariants } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import type { VariantProps } from "class-variance-authority";

/**
 * Topic filter options.
 *
 * Stage 2 only: there is no GET /topics endpoint, so the filter list
 * is the 14 topics from the product blueprint, hardcoded here. The
 * selected topic is passed to the API as the `topic` query param, so
 * filtering itself is server-side. A dedicated topics endpoint would
 * replace this list in a later stage.
 */
const TOPICS = [
  "Arrays",
  "Strings",
  "Hashing",
  "Binary Search",
  "Sorting",
  "Linked Lists",
  "Stacks",
  "Queues",
  "Trees",
  "Graphs",
  "Dynamic Programming",
  "Greedy",
  "Backtracking",
  "Mathematics",
] as const;

const DIFFICULTIES: Array<"All" | Difficulty> = ["All", "Easy", "Medium", "Hard"];

type SortOption = "title" | "difficulty" | "newest";

const SORT_OPTIONS: Array<{ value: SortOption; label: string }> = [
  { value: "title", label: "Title A–Z" },
  { value: "difficulty", label: "Difficulty" },
  { value: "newest", label: "Newest" },
];

const PAGE_SIZE = 20;
const SEARCH_DEBOUNCE_MS = 300;

type DifficultyBadgeVariant = VariantProps<typeof badgeVariants>["variant"];

function difficultyVariant(difficulty: Difficulty): DifficultyBadgeVariant {
  switch (difficulty) {
    case "Easy":
      return "success";
    case "Medium":
      return "warning";
    case "Hard":
      return "danger";
  }
}

function sortParams(sort: SortOption): {
  sort_by: "title" | "difficulty" | "created_at";
  sort_order: "asc" | "desc";
} {
  switch (sort) {
    case "title":
      return { sort_by: "title", sort_order: "asc" };
    case "difficulty":
      return { sort_by: "difficulty", sort_order: "asc" };
    case "newest":
      return { sort_by: "created_at", sort_order: "desc" };
  }
}

function ProblemRow({ problem }: { problem: ProblemSummary }) {
  return (
    <Card>
      <CardContent className="flex flex-col gap-2 p-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="space-y-1.5">
          <Link
            href={`/problems/${problem.slug}`}
            className="text-base font-semibold hover:text-secondary hover:underline"
          >
            {problem.title}
          </Link>
          <div className="flex flex-wrap items-center gap-1.5">
            <Badge variant={difficultyVariant(problem.difficulty)}>
              {problem.difficulty}
            </Badge>
            {problem.topics.map((topic) => (
              <Badge key={topic} variant="outline">
                {topic}
              </Badge>
            ))}
          </div>
        </div>
        <p className="shrink-0 text-xs text-muted">
          {problem.time_limit_ms} ms · {problem.memory_limit_mb} MB
        </p>
      </CardContent>
    </Card>
  );
}

function LoadingSkeletons() {
  return (
    <div className="space-y-3" aria-label="Loading problems">
      {Array.from({ length: 5 }).map((_, index) => (
        <div
          key={index}
          className="h-[92px] animate-pulse rounded-xl border border-border bg-surface"
        />
      ))}
    </div>
  );
}

type ListState =
  | { status: "loading" }
  | { status: "ok"; data: ProblemListResponse }
  | { status: "error"; message: string };

export default function ProblemsPage() {
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [difficulty, setDifficulty] = useState<"All" | Difficulty>("All");
  const [topic, setTopic] = useState<string>("All");
  const [sort, setSort] = useState<SortOption>("title");
  const [page, setPage] = useState(1);
  const [listState, setListState] = useState<ListState>({ status: "loading" });
  const [reloadToken, setReloadToken] = useState(0);

  // Debounce the search input so we don't fire a request per keystroke.
  // The loading state is set here (timer callback), not in an effect.
  useEffect(() => {
    const timer = setTimeout(() => {
      setListState({ status: "loading" });
      setDebouncedSearch(search);
      setPage(1);
    }, SEARCH_DEBOUNCE_MS);
    return () => clearTimeout(timer);
  }, [search]);

  // Fetch whenever filters change. State is only updated inside the
  // promise callbacks — never synchronously in this effect body.
  useEffect(() => {
    const controller = new AbortController();
    listProblems(
      {
        page,
        page_size: PAGE_SIZE,
        ...(difficulty !== "All" ? { difficulty } : {}),
        ...(topic !== "All" ? { topic } : {}),
        ...(debouncedSearch.trim() ? { search: debouncedSearch.trim() } : {}),
        ...sortParams(sort),
      },
      controller.signal,
    )
      .then((result) => setListState({ status: "ok", data: result }))
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setListState({
          status: "error",
          message:
            err instanceof ApiError
              ? err.message
              : "Could not load problems. Check that the backend is running.",
        });
      });
    return () => controller.abort();
  }, [page, difficulty, topic, debouncedSearch, sort, reloadToken]);

  const data = listState.status === "ok" ? listState.data : null;
  const loading = listState.status === "loading";
  const error = listState.status === "error" ? listState.message : null;
  const totalPages = data?.total_pages ?? 1;

  function applyDifficulty(next: "All" | Difficulty) {
    setListState({ status: "loading" });
    setDifficulty(next);
    setPage(1);
  }

  function applyTopic(next: string) {
    setListState({ status: "loading" });
    setTopic(next);
    setPage(1);
  }

  function applySort(next: SortOption) {
    setListState({ status: "loading" });
    setSort(next);
    setPage(1);
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6 px-6 py-12">
      <section className="space-y-2">
        <h1 className="text-3xl font-bold tracking-tight">Problems</h1>
        <p className="text-muted">
          Browse the catalogue. Pick a problem to read its statement —
          solving and judging arrive in Stage 3.
        </p>
      </section>

      <section className="space-y-4" aria-label="Filters">
        <input
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          placeholder="Search by title…"
          aria-label="Search problems by title"
          className="h-10 w-full rounded-md border border-border bg-elevated px-3 text-sm text-foreground placeholder:text-muted focus:outline-2 focus:outline-primary"
        />

        <div className="flex flex-wrap items-center gap-2">
          <span className="text-sm text-muted">Difficulty:</span>
          {DIFFICULTIES.map((option) => (
            <Button
              key={option}
              type="button"
              size="sm"
              variant={difficulty === option ? "default" : "outline"}
              onClick={() => applyDifficulty(option)}
              aria-pressed={difficulty === option}
            >
              {option}
            </Button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <label htmlFor="topic-filter" className="text-sm text-muted">
            Topic:
          </label>
          <select
            id="topic-filter"
            value={topic}
            onChange={(event) => applyTopic(event.target.value)}
            className="h-9 rounded-md border border-border bg-elevated px-2 text-sm text-foreground focus:outline-2 focus:outline-primary"
          >
            <option value="All">All topics</option>
            {TOPICS.map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </select>

          <label htmlFor="sort" className="ml-2 text-sm text-muted">
            Sort:
          </label>
          <select
            id="sort"
            value={sort}
            onChange={(event) => applySort(event.target.value as SortOption)}
            className="h-9 rounded-md border border-border bg-elevated px-2 text-sm text-foreground focus:outline-2 focus:outline-primary"
          >
            {SORT_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
      </section>

      {loading && <LoadingSkeletons />}

      {!loading && error && (
        <Card>
          <CardContent className="space-y-3 p-6 text-center">
            <p className="text-sm text-red-400" role="alert">
              {error}
            </p>
            <Button
              onClick={() => {
                setListState({ status: "loading" });
                setReloadToken((value) => value + 1);
              }}
            >
              Retry
            </Button>
          </CardContent>
        </Card>
      )}

      {!loading && !error && data && data.items.length === 0 && (
        <Card>
          <CardContent className="p-6 text-center text-sm text-muted">
            No problems match your filters. Try a different search, topic or
            difficulty.
          </CardContent>
        </Card>
      )}

      {!loading && !error && data && data.items.length > 0 && (
        <>
          <p className="text-sm text-muted" aria-live="polite">
            {data.total} problem{data.total === 1 ? "" : "s"} found
          </p>
          <div className="space-y-3">
            {data.items.map((problem) => (
              <ProblemRow key={problem.id} problem={problem} />
            ))}
          </div>

          <nav
            className="flex items-center justify-between"
            aria-label="Pagination"
          >
            <Button
              variant="outline"
              disabled={page <= 1}
              onClick={() => {
                setListState({ status: "loading" });
                setPage((value) => Math.max(1, value - 1));
              }}
            >
              ← Prev
            </Button>
            <span className="text-sm text-muted">
              Page {page} of {totalPages}
            </span>
            <Button
              variant="outline"
              disabled={page >= totalPages}
              onClick={() => {
                setListState({ status: "loading" });
                setPage((value) => Math.min(totalPages, value + 1));
              }}
            >
              Next →
            </Button>
          </nav>
        </>
      )}
    </div>
  );
}
