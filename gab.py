"""Contrat local de recherche pour la Partie B.

Ce module sert de version simple et testable du contrat fonctionnel:
- entrée: une question utilisateur;
- sortie: une liste de chunks de code triés par score;
- limite V1: 3 résultats maximum.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

# Nombre maximal de chunks retournés pour la V1.
MAX_RESULTS_V1 = 3


@dataclass(frozen=True)
class CodeChunk:
    """Format d'un extrait de code retourné par la recherche.

    Attributs:
        - file_path (str): chemin relatif du fichier source.
        - start_line (int): première ligne incluse dans l'extrait.
        - end_line (int): dernière ligne incluse dans l'extrait.
        - content (str): contenu textuel de l'extrait.
        - score (float): score de pertinence (plus grand = plus pertinent).
    """

    file_path: str
    start_line: int
    end_line: int
    content: str
    score: float


def _normalize_query(query: str) -> str:
    """Nettoie et valide la question utilisateur.

    Args:
        - query (str): question brute fournie par l'utilisateur.

    Returns:
        - str: question normalisée (trim des espaces en bord).

    Raises:
        - ValueError: si la question est vide après normalisation.
    """
    normalized = query.strip()
    if not normalized:
        raise ValueError("query must be a non-empty string")
    return normalized


def _normalize_top_k(top_k: int) -> int:
    """Valide et borne le nombre maximum de résultats retournés.

    Args:
        - top_k (int): nombre de résultats demandés.

    Returns:
        - int: valeur validée, limitée à MAX_RESULTS_V1.

    Raises:
        - ValueError: si top_k est inférieur ou égal à 0.
    """
    if top_k <= 0:
        raise ValueError("top_k must be greater than 0")
    return min(top_k, MAX_RESULTS_V1)


def _validate_chunk(chunk: CodeChunk) -> CodeChunk:
    """Vérifie qu'un chunk respecte le contrat minimal de sortie.

    Args:
        - chunk (CodeChunk): chunk à contrôler.

    Returns:
        - CodeChunk: même chunk si valide.

    Raises:
        - ValueError: si le chemin est vide ou si les lignes sont incohérentes.
    """
    if not chunk.file_path.strip():
        raise ValueError("chunk.file_path must be non-empty")
    if chunk.start_line <= 0 or chunk.end_line < chunk.start_line:
        raise ValueError("chunk line range is invalid")
    return chunk


def search(query: str, candidates: Iterable[CodeChunk] | None = None, top_k: int = 3) -> list[CodeChunk]:
    """Retourne les meilleurs extraits de code selon un score déjà calculé.

    Cette fonction implémente le contrat fonctionnel du Step 1:
    - entrée: une question utilisateur;
    - sortie: une liste de chunks triés par score (top 3 max en V1);
    - si aucun candidat: retourne une liste vide sans erreur.

    Args:
        - query (str): question de l'utilisateur.
        - candidates (Iterable[CodeChunk] | None): chunks potentiels à classer.
        - top_k (int): nombre maximum de résultats souhaités.

    Returns:
        - list[CodeChunk]: chunks triés par score décroissant, bornés à top_k.

    Raises:
        - ValueError: si query est vide, top_k invalide, ou chunk mal formé.

    Note:
        - Le ranking sémantique via embeddings/vector DB sera ajouté aux étapes suivantes.
    """
    _normalize_query(query)
    k = _normalize_top_k(top_k)

    if candidates is None:
        return []

    validated = [_validate_chunk(chunk) for chunk in candidates]
    ranked = sorted(validated, key=lambda chunk: chunk.score, reverse=True)
    return ranked[:k]


if __name__ == "__main__":
    # Short example for Step 1 contract.
    example_query = "How does login work?"
    example_candidates = [
        CodeChunk("backend/app/api/routes.py", 60, 95, "...login route...", 0.82),
        CodeChunk("backend/app/services/auth.py", 10, 44, "...auth service...", 0.79),
        CodeChunk("backend/app/schemas.py", 5, 20, "...request model...", 0.71),
        CodeChunk("frontend/lib/api.js", 1, 40, "...frontend call...", 0.63),
    ]

    for chunk in search(example_query, example_candidates, top_k=3):
        print(f"{chunk.file_path}:{chunk.start_line}-{chunk.end_line} score={chunk.score:.2f}")
