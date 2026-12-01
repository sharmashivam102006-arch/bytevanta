"use client";

import { useHealth } from "@/hooks/use-health";
import { Badge } from "@/components/ui/badge";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

/** Live backend connectivity indicator for the Stage 1 shell. */
export function HealthStatus() {
  const health = useHealth();

  return (
    <Card>
      <CardHeader>
        <CardTitle>Backend connection</CardTitle>
        <CardDescription>
          Live check against GET /health on the FastAPI backend.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        {health.status === "checking" && (
          <Badge variant="outline">Checking…</Badge>
        )}
        {health.status === "ok" && (
          <>
            <Badge variant="success">Connected</Badge>
            <dl className="grid grid-cols-2 gap-2 font-mono text-sm">
              <dt className="text-muted">service</dt>
              <dd>{health.data.service}</dd>
              <dt className="text-muted">version</dt>
              <dd>{health.data.version}</dd>
              <dt className="text-muted">database</dt>
              <dd>{health.data.database}</dd>
              <dt className="text-muted">environment</dt>
              <dd>{health.data.environment}</dd>
            </dl>
          </>
        )}
        {health.status === "unavailable" && (
          <>
            <Badge variant="danger">Backend unavailable</Badge>
            <p className="text-sm text-muted">{health.message}</p>
          </>
        )}
      </CardContent>
    </Card>
  );
}
