"""Moteur de mémoire/recherche pour le pipeline RAG.

Ce module fournit:
- build_index: découpe les fichiers en chunks indexables;
- search_chunks: applique une recherche top-k via ChromaDB + embeddings;
- generate_answer: génère une réponse à partir des chunks trouvés.
"""

from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ai_engine.engine import call_ai

MAX_RESULTS_V1 = 3
TOKEN_REGEX = re.compile(r"[A-Za-z0-9_]{2,}")

_CHROMA_CLIENT: Any | None = None
_EMBEDDING_MODEL: Any | None = None


@dataclass(frozen=True)
class CodeChunk:
    """Chunk de code utilisé comme unité de recherche de contexte.

    Attributs:
        - file_path (str): chemin relatif du fichier source.
        - start_line (int): première ligne du chunk (incluse).
        - end_line (int): dernière ligne du chunk (incluse).
        - content (str): texte du chunk.
        - score (float): score de pertinence calculé à la recherche.
    """

    file_path: str
    start_line: int
    end_line: int
    content: str
    score: float = 0.0
    
@dataclass
class VectorIndex:
    """Regroupe l'état de l'index vectoriel construit depuis les chunks.

    Attributs:
        - collection_name (str): nom de la collection Chroma associée à la session.
        - chunks_by_id (dict[str, CodeChunk]): mapping id chunk -> chunk complet.
    """

    collection_name: str
    chunks_by_id: dict[str, CodeChunk]


def _embedding_model_name() -> str:
    """Retourne le nom du modèle d'embedding configuré."""
    model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2").strip()
    if not model_name:
        return "all-MiniLM-L6-v2"
    return model_name


def _get_embedding_model() -> Any:
    """Charge le modèle d'embedding à la demande et le met en cache."""
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is not None:
        return _EMBEDDING_MODEL

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:  # pragma: no cover - dépendance runtime
        raise ValueError(
            "sentence-transformers n'est pas installé. Installez les dépendances backend."
        ) from exc

    _EMBEDDING_MODEL = SentenceTransformer(_embedding_model_name())
    return _EMBEDDING_MODEL


def _get_chroma_client() -> Any:
    """Crée/récupère un client Chroma en mémoire pour le process courant."""
    global _CHROMA_CLIENT
    if _CHROMA_CLIENT is not None:
        return _CHROMA_CLIENT

    try:
        import chromadb
    except ImportError as exc:  # pragma: no cover - dépendance runtime
        raise ValueError("chromadb n'est pas installé. Installez les dépendances backend.") from exc

    _CHROMA_CLIENT = chromadb.Client()
    return _CHROMA_CLIENT


def _embed_texts(texts: list[str]) -> list[list[float]]:
    """Encode une liste de textes en embeddings normalisés."""
    if not texts:
        return []

    model = _get_embedding_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    return vectors.tolist()


def _collection_name_for_root(root: Path) -> str:
    """Construit un nom de collection stable et isolé par dossier source."""
    digest = hashlib.sha1(str(root.resolve()).encode("utf-8")).hexdigest()[:16]
    return f"repo_{digest}"


def _delete_collection(collection_name: str) -> None:
    """Supprime une collection Chroma si elle existe."""
    if not collection_name:
        return

    try:
        client = _get_chroma_client()
        client.delete_collection(name=collection_name)
    except Exception:
        # Collection absente ou backend vectoriel indisponible.
        pass


def _tokenize(text: str) -> set[str]:
    """Transforme un texte en ensemble de tokens normalisés.

    Args:
        - text (str): texte à tokeniser.

    Returns:
        - set[str]: tokens en minuscule, sans doublons.
    """
    return {token.lower() for token in TOKEN_REGEX.findall(text)}


def _load_chunking_config() -> tuple[int, int]:
    """Charge la configuration de chunking depuis l'environnement.

    Returns:
        - tuple[int, int]: (chunk_size_lines, chunk_overlap_lines).
    """
    try:
        chunk_size_lines = int(os.getenv("CHUNK_SIZE_LINES", "80"))
    except ValueError:
        chunk_size_lines = 80
    chunk_size_lines = max(10, chunk_size_lines)

    try:
        chunk_overlap_lines = int(os.getenv("CHUNK_OVERLAP_LINES", "15"))
    except ValueError:
        chunk_overlap_lines = 15
    chunk_overlap_lines = max(0, min(chunk_overlap_lines, chunk_size_lines - 1))

    return chunk_size_lines, chunk_overlap_lines


def _iter_chunks(content: str, chunk_size_lines: int, chunk_overlap_lines: int) -> list[tuple[int, int, str]]:
    """Découpe un fichier texte en chunks de lignes avec chevauchement.

    Args:
        - content (str): contenu complet du fichier.
        - chunk_size_lines (int): nombre de lignes par chunk.
        - chunk_overlap_lines (int): chevauchement entre deux chunks.

    Returns:
        - list[tuple[int, int, str]]: tuples (start_line, end_line, content).
    """
    lines = content.splitlines()
    if not lines:
        return []

    step = max(1, chunk_size_lines - chunk_overlap_lines)
    chunks: list[tuple[int, int, str]] = []

    start = 0
    while start < len(lines):
        end = min(start + chunk_size_lines, len(lines))
        chunk_content = "\n".join(lines[start:end]).strip()
        if chunk_content:
            chunks.append((start + 1, end, chunk_content))

        if end >= len(lines):
            break
        start += step

    return chunks


def build_index(source_dir: str | Path) -> VectorIndex:
    """Construit un index de chunks à partir du dossier source filtré.

    Args:
        - source_dir (str | Path): dossier contenant les sources texte.

    Returns:
        - VectorIndex: index vectoriel construit.

    Raises:
        - ValueError: si le dossier source n'existe pas.
    """
    root = Path(source_dir)
    if not root.exists():
        raise ValueError(f"source_dir does not exist: {root}")

    chunk_size_lines, chunk_overlap_lines = _load_chunking_config()
    collection_name = _collection_name_for_root(root)
    index = VectorIndex(collection_name=collection_name, chunks_by_id={})

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue

        try:
            raw_content = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue

        if not raw_content.strip():
            continue

        relative_path = path.relative_to(root).as_posix()
        chunks = _iter_chunks(
            raw_content,
            chunk_size_lines=chunk_size_lines,
            chunk_overlap_lines=chunk_overlap_lines,
        )
        for start_line, end_line, chunk_content in chunks:
            chunk_id = f"{relative_path}:{start_line}:{end_line}"
            index.chunks_by_id[chunk_id] = CodeChunk(
                file_path=relative_path,
                start_line=start_line,
                end_line=end_line,
                content=chunk_content,
                score=0.0,
            )

    if not index.chunks_by_id:
        return index

    # Indexation vectorielle des chunks dans ChromaDB.
    _delete_collection(collection_name)
    client = _get_chroma_client()

    collection = client.create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )

    chunk_ids = list(index.chunks_by_id.keys())
    chunk_docs = [index.chunks_by_id[chunk_id].content for chunk_id in chunk_ids]
    chunk_embeddings = _embed_texts(chunk_docs)
    chunk_metadatas = [
        {
            "file_path": index.chunks_by_id[chunk_id].file_path,
            "start_line": index.chunks_by_id[chunk_id].start_line,
            "end_line": index.chunks_by_id[chunk_id].end_line,
        }
        for chunk_id in chunk_ids
    ]

    collection.upsert(
        ids=chunk_ids,
        documents=chunk_docs,
        embeddings=chunk_embeddings,
        metadatas=chunk_metadatas,
    )

    return index


def cleanup_index(index: VectorIndex) -> None:
    """Nettoie les ressources vectorielles associées à un index de session."""
    _delete_collection(index.collection_name)


def _score_chunk(query: str, chunk: CodeChunk) -> float:
    """Calcule un score de similarité lexical simple pour la V1.

    Args:
        - query (str): question utilisateur normalisée.
        - chunk (CodeChunk): chunk candidat.

    Returns:
        - float: score dans [0, 1] basé sur l'intersection des tokens.
    """
    query_tokens = _tokenize(query)
    if not query_tokens:
        return 0.0

    chunk_tokens = _tokenize(chunk.content)
    if not chunk_tokens:
        return 0.0

    overlap = query_tokens.intersection(chunk_tokens)
    if not overlap:
        return 0.0

    # Score simple et deterministe pour la V1.
    return len(overlap) / len(query_tokens)


def search_chunks(index: VectorIndex, query: str, top_k: int = 3) -> list[CodeChunk]:
    """Applique le contrat de recherche Step 1 (question -> top chunks).

    Args:
        - index (VectorIndex): index vectoriel préconstruit.
        - query (str): question de l'utilisateur.
        - top_k (int): nombre max de résultats demandés.

    Returns:
        - list[CodeChunk]: chunks triés par score décroissant.

    Raises:
        - ValueError: si query est vide ou si top_k est invalide.
    """
    normalized_query = query.strip()
    if not normalized_query:
        raise ValueError("query must be a non-empty string")
    if top_k <= 0:
        raise ValueError("top_k must be greater than 0")
    if not index.chunks_by_id:
        return []

    effective_top_k = min(top_k, MAX_RESULTS_V1)
    target_k = min(effective_top_k, len(index.chunks_by_id))

    try:
        client = _get_chroma_client()
        collection = client.get_collection(name=index.collection_name)
        query_embedding = _embed_texts([normalized_query])[0]
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=target_k,
            include=["distances"],
        )

        result_ids = results.get("ids", [[]])
        top_ids = result_ids[0] if result_ids else []
        result_distances = results.get("distances", [[]])
        top_distances = result_distances[0] if result_distances else []

        scored_chunks: list[CodeChunk] = []
        for position, chunk_id in enumerate(top_ids):
            chunk = index.chunks_by_id.get(chunk_id)
            if chunk is None:
                continue

            distance = top_distances[position] if position < len(top_distances) else 1.0
            score = max(0.0, 1.0 - float(distance))

            scored_chunks.append(
                CodeChunk(
                    file_path=chunk.file_path,
                    start_line=chunk.start_line,
                    end_line=chunk.end_line,
                    content=chunk.content,
                    score=score,
                )
            )

        return scored_chunks[:effective_top_k]

    except Exception:
        # Fallback local en cas d'indisponibilité Chroma/embeddings.
        pass

    scored_chunks: list[CodeChunk] = []
    for chunk in index.chunks_by_id.values():
        score = _score_chunk(normalized_query, chunk)
        if score <= 0:
            continue
        scored_chunks.append(
            CodeChunk(
                file_path=chunk.file_path,
                start_line=chunk.start_line,
                end_line=chunk.end_line,
                content=chunk.content,
                score=score,
            )
        )

    ranked = sorted(
        scored_chunks,
        key=lambda candidate: (candidate.score, candidate.file_path, candidate.start_line),
        reverse=True,
    )
    return ranked[:effective_top_k]


def generate_answer(question: str, chunks: list[CodeChunk], repo_url: str) -> str:
    """Génère la réponse finale du chatbot à partir des chunks récupérés.

    Args:
        - question (str): question utilisateur.
        - chunks (list[CodeChunk]): extraits de code jugés pertinents.
        - repo_url (str): URL du dépôt analysé.

    Returns:
        - str: texte de réponse utilisateur (ou message d'erreur contrôlé).
    """
    if not chunks:
        return (
            "Je n'ai pas trouve d'extraits de code suffisamment pertinents pour repondre a cette "
            f"question dans {repo_url}."
        )

    files_payload = [{"name": chunk.file_path, "content": chunk.content} for chunk in chunks]
    enriched_question = (
        f"Repository: {repo_url}\n"
        f"Question: {question}\n"
        "Reponds en te basant uniquement sur les extraits fournis."
    )

    try:
        return call_ai(enriched_question, files_payload)
    except Exception as exc:  # pragma: no cover - defensive fallback
        return f"Erreur pendant la generation de reponse: {exc}"
