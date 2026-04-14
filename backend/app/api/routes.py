from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, HTTPException

from ai_engine.pole3 import build_index, generate_answer, search_chunks
from app.config import settings
from app.schemas import (
    ChatRequest,
    ChatResponse,
    IngestRequest,
    IngestResponse,
    RelevantChunk,
)
from app.services.git_ingest import clone_and_filter_repository, normalize_and_validate_github_url
from app.session_store import SessionContext, session_store

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/ingest", response_model=IngestResponse)
def ingest_repository(payload: IngestRequest) -> IngestResponse:
    session_store.cleanup_expired(settings.session_ttl_minutes)

    session_id = payload.session_id or str(uuid4())

    if payload.session_id:
        session_store.remove_context(payload.session_id)

    try:
        github_url = normalize_and_validate_github_url(payload.github_url)
        ingest_result = clone_and_filter_repository(github_url, session_id, settings)
        index = build_index(ingest_result.source_dir)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - defensive error boundary
        raise HTTPException(status_code=500, detail=f"Unexpected ingestion error: {exc}") from exc

    context = SessionContext(
        session_id=session_id,
        repo_url=github_url,
        workspace_dir=ingest_result.workspace_dir,
        source_dir=ingest_result.source_dir,
        index=index,
        file_count=ingest_result.file_count,
        total_bytes=ingest_result.total_bytes,
    )
    session_store.set_context(context)

    return IngestResponse(
        session_id=session_id,
        github_url=github_url,
        file_count=ingest_result.file_count,
        total_bytes=ingest_result.total_bytes,
        message="Repository ingested successfully",
    )


@router.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    session_store.cleanup_expired(settings.session_ttl_minutes)

    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    context = session_store.get_context(payload.session_id)
    if context is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found. Please call /ingest before chatting.",
        )

    chunks = search_chunks(context.index, payload.question, top_k=settings.rag_top_k)
    answer = generate_answer(payload.question, chunks, context.repo_url)

    serialized_chunks: list[RelevantChunk] = []
    for chunk in chunks:
        preview = chunk.content
        if len(preview) > 700:
            preview = f"{preview[:700]}\n..."

        serialized_chunks.append(
            RelevantChunk(
                file_path=chunk.file_path,
                start_line=chunk.start_line,
                end_line=chunk.end_line,
                content_preview=preview,
                score=chunk.score,
            )
        )

    return ChatResponse(
        session_id=context.session_id,
        project_url=context.repo_url,
        answer=answer,
        relevant_chunks=serialized_chunks,
    )
