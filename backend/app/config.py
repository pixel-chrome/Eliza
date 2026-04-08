from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer


def _env_int(name: str, default_value: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default_value
    try:
        return int(raw)
    except ValueError:
        return default_value


@dataclass(frozen=True)
class Settings:
    temp_root: Path
    max_repo_size_bytes: int
    max_source_files: int
    max_source_bytes: int
    max_single_file_bytes: int
    session_ttl_minutes: int
    rag_top_k: int
    cors_origins: list[str]


def load_settings() -> Settings:
    temp_root = Path(os.getenv("BRIDGE_TEMP_ROOT", "/tmp/eliza_bridge"))
    temp_root.mkdir(parents=True, exist_ok=True)

    origins_raw = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )
    origins = [origin.strip() for origin in origins_raw.split(",") if origin.strip()]

    return Settings(
        temp_root=temp_root,
        max_repo_size_bytes=_env_int("MAX_REPO_SIZE_MB", 75) * 1024 * 1024,
        max_source_files=_env_int("MAX_SOURCE_FILES", 2000),
        max_source_bytes=_env_int("MAX_SOURCE_BYTES_MB", 30) * 1024 * 1024,
        max_single_file_bytes=_env_int("MAX_SINGLE_FILE_MB", 3) * 1024 * 1024,
        session_ttl_minutes=_env_int("SESSION_TTL_MINUTES", 180),
        rag_top_k=max(1, _env_int("RAG_TOP_K", 5)),
        cors_origins=origins,
    )


settings = load_settings()

# Initialisation de ChromaDB et du modèle de sentence embedding
model = SentenceTransformer("all-MiniLM-L6-v2")
docs = ["login endpoint", "auth middleware", "frontend button"]
emb = model.encode(docs)

client = chromadb.Client()
col = client.create_collection("step2_demo")
col.add(ids=["1", "2", "3"], documents=docs, embeddings=emb.tolist())

q = model.encode(["how login works"])
res = col.query(query_embeddings=q.tolist(), n_results=3)
print(res["ids"][0])