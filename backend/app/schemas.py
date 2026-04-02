from __future__ import annotations

from pydantic import BaseModel, Field


class IngestRequest(BaseModel):
    github_url: str = Field(..., examples=["https://github.com/owner/repo"])
    session_id: str | None = None


class IngestResponse(BaseModel):
    session_id: str
    github_url: str
    file_count: int
    total_bytes: int
    message: str


class ChatRequest(BaseModel):
    session_id: str
    question: str


class RelevantChunk(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    content_preview: str
    score: float


class ChatResponse(BaseModel):
    session_id: str
    project_url: str
    answer: str
    relevant_chunks: list[RelevantChunk] = Field(default_factory=list)
