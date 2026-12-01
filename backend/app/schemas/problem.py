"""Problem request/response schemas.

Pydantic schemas only — ORM models are never returned. The detail
schema carries ``examples`` (the SAMPLE cases from the problem's
JSON column) and never hidden test cases; the list schema carries
even less.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class Example(BaseModel):
    input: str
    output: str
    explanation: str | None = None


class ProblemSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    title: str
    difficulty: str
    topics: list[str] = Field(default_factory=list)
    time_limit_ms: int
    memory_limit_mb: int
    created_at: datetime


class ProblemDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    slug: str
    title: str
    description: str
    difficulty: str
    topics: list[str] = Field(default_factory=list)
    constraints: str | None
    input_format: str | None
    output_format: str | None
    examples: list[Example] = Field(default_factory=list)
    hints: list[str] | None
    time_limit_ms: int
    memory_limit_mb: int
    is_published: bool
    created_at: datetime
    updated_at: datetime


class ProblemListResponse(BaseModel):
    items: list[ProblemSummary]
    total: int
    page: int
    page_size: int
    total_pages: int
