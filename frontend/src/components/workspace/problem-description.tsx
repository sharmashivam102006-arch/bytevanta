import { memo } from "react";
import type { Difficulty, ProblemDetail } from "@/types/api";
import { Badge, type badgeVariants } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { VariantProps } from "class-variance-authority";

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

/**
 * Left panel of the solving workspace: the problem statement, reused
 * verbatim from the Stage 2 detail page. Memoized so keystrokes in
 * the editor (which re-render the workspace) do not re-render the
 * description.
 */
export const ProblemDescription = memo(function ProblemDescription({
  problem,
}: {
  problem: ProblemDetail;
}) {
  return (
    <article className="space-y-6">
      <header className="space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant={difficultyVariant(problem.difficulty)}>
            {problem.difficulty}
          </Badge>
          {problem.topics.map((topic) => (
            <Badge key={topic} variant="outline">
              {topic}
            </Badge>
          ))}
        </div>
        <h1 className="text-3xl font-bold tracking-tight">{problem.title}</h1>
        <p className="text-sm text-muted">
          Time limit: {problem.time_limit_ms} ms · Memory limit:{" "}
          {problem.memory_limit_mb} MB
        </p>
      </header>

      <section>
        <h2 className="mb-2 text-lg font-semibold">Description</h2>
        {/* Plain text with preserved line breaks. No Markdown renderer
            is added — descriptions render as authored. */}
        <p className="whitespace-pre-line text-foreground/90">
          {problem.description}
        </p>
      </section>

      {problem.constraints && (
        <section>
          <h2 className="mb-2 text-lg font-semibold">Constraints</h2>
          <p className="whitespace-pre-line text-sm text-muted">
            {problem.constraints}
          </p>
        </section>
      )}

      {problem.input_format && (
        <section>
          <h2 className="mb-2 text-lg font-semibold">Input format</h2>
          <p className="whitespace-pre-line text-sm text-muted">
            {problem.input_format}
          </p>
        </section>
      )}

      {problem.output_format && (
        <section>
          <h2 className="mb-2 text-lg font-semibold">Output format</h2>
          <p className="whitespace-pre-line text-sm text-muted">
            {problem.output_format}
          </p>
        </section>
      )}

      {problem.examples.length > 0 && (
        <section className="space-y-3">
          <h2 className="text-lg font-semibold">Examples</h2>
          {problem.examples.map((example, index) => (
            <Card key={index}>
              <CardHeader>
                <CardTitle className="text-base">
                  Example {index + 1}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div>
                  <p className="mb-1 text-xs font-medium text-muted">Input</p>
                  <pre className="overflow-x-auto rounded-md border border-border bg-elevated p-3 font-mono text-sm">
                    {example.input}
                  </pre>
                </div>
                <div>
                  <p className="mb-1 text-xs font-medium text-muted">Output</p>
                  <pre className="overflow-x-auto rounded-md border border-border bg-elevated p-3 font-mono text-sm">
                    {example.output}
                  </pre>
                </div>
                {example.explanation && (
                  <p className="text-sm text-muted">{example.explanation}</p>
                )}
              </CardContent>
            </Card>
          ))}
        </section>
      )}

      {problem.hints && problem.hints.length > 0 && (
        <section className="space-y-2">
          <h2 className="text-lg font-semibold">Hints</h2>
          {problem.hints.map((hint, index) => (
            <details
              key={index}
              className="rounded-md border border-border bg-surface px-4 py-2"
            >
              <summary className="cursor-pointer text-sm font-medium">
                Hint {index + 1}
              </summary>
              <p className="mt-2 whitespace-pre-line text-sm text-muted">
                {hint}
              </p>
            </details>
          ))}
        </section>
      )}
    </article>
  );
});
