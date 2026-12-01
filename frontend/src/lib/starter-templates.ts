/**
 * Starter code templates for the problem-solving workspace.
 *
 * Stage 3A: stdin/stdout templates only — BYTEVANTA problems are
 * stdin/stdout style (see backend/app/db/seed_data.py). Nothing here
 * invents an input format: the generic template is the same for every
 * problem, and the optional problem header only repeats the problem's
 * own title and its input/output format, taken from the live API
 * response, as comments.
 *
 * Templates live in this module — never as inline strings inside
 * React components.
 */
import type { ProblemDetail } from "@/types/api";
import type { SupportedLanguageId } from "./workspace";

const CPP_TEMPLATE = `#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    // Read input from stdin and print the answer to stdout.

    return 0;
}
`;

const PYTHON_TEMPLATE = `import sys


def solve() -> None:
    data = sys.stdin.read().strip().split()
    if not data:
        return
    # Parse the input and print the answer to stdout.


if __name__ == "__main__":
    solve()
`;

const JAVA_TEMPLATE = `import java.io.*;
import java.util.*;

public class Main {
    public static void main(String[] args) throws Exception {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        // Read input from stdin and print the answer to stdout.
    }
}
`;

const TEMPLATES: Record<SupportedLanguageId, string> = {
  cpp: CPP_TEMPLATE,
  python: PYTHON_TEMPLATE,
  java: JAVA_TEMPLATE,
};

/**
 * The comment marker for a language, used for the problem header.
 */
function commentPrefix(languageId: SupportedLanguageId): string {
  return languageId === "python" ? "#" : "//";
}

export interface TemplateProblemInfo {
  title: string;
  input_format: string | null;
  output_format: string | null;
}

function problemHeader(
  languageId: SupportedLanguageId,
  problem: TemplateProblemInfo,
): string {
  const prefix = commentPrefix(languageId);
  const lines: string[] = [`${prefix} ${problem.title}`, prefix];
  if (problem.input_format) {
    lines.push(`${prefix} Input:`);
    for (const line of problem.input_format.split("\n")) {
      lines.push(`${prefix} ${line}`);
    }
  }
  if (problem.output_format) {
    lines.push(`${prefix} Output:`);
    for (const line of problem.output_format.split("\n")) {
      lines.push(`${prefix} ${line}`);
    }
  }
  lines.push(prefix, "");
  return lines.join("\n");
}

/**
 * Starter template for a language. When the problem is known, the
 * template is prefixed with a comment header repeating that
 * problem's own title and input/output format (from the API). The
 * code body itself is the same generic stdin/stdout template for
 * every problem — no per-problem parsing is invented here.
 */
export function getStarterTemplate(
  languageId: SupportedLanguageId,
  problem?: Pick<
    ProblemDetail,
    "title" | "input_format" | "output_format"
  > | null,
): string {
  const body = TEMPLATES[languageId];
  if (!problem) return body;
  return problemHeader(languageId, problem) + body;
}
