"""Retrieval des tickets historiques.

Code repris de notebooks/03_RAG.ipynb (étapes 1 à 3 de la fonction `rag`),
encapsulé dans une classe : le modèle d'embeddings et la collection ChromaDB
existante sont chargés une seule fois au démarrage, sans réindexation.
"""

import ast
from functools import lru_cache

import chromadb
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

from app.config import settings


class TicketMatch(BaseModel):
    """Un ticket historique retrouvé (= une ligne de `results` dans le notebook)."""

    ticket_id: str
    title: str
    category: str
    type: str
    priority: str
    solution: str
    tags: list[str]
    similarity: float


def _parse_tags(raw: str) -> list[str]:
    # Les tags ont été stockés via str(list) -> "['Network', 'VPN']"
    try:
        value = ast.literal_eval(raw)
        return [str(t) for t in value] if isinstance(value, list) else [str(value)]
    except (ValueError, SyntaxError):
        return [raw] if raw else []


def _clean(value: str | None) -> str:
    # Les valeurs manquantes du CSV ont été stockées sous forme de chaîne "nan"
    return "" if value is None or value.strip().lower() == "nan" else value


def _to_match(ticket_id: str, metadata: dict, similarity: float) -> TicketMatch:
    return TicketMatch(
        ticket_id=ticket_id,
        title=_clean(metadata.get("title")),
        category=metadata.get("category", ""),
        type=metadata.get("type", ""),
        priority=metadata.get("priority", ""),
        solution=metadata.get("solution", ""),
        tags=_parse_tags(metadata.get("tags", "")),
        similarity=round(similarity, 4),
    )


class TicketRetriever:
    def __init__(self, chroma_path: str, collection_name: str, embedding_model: str):
        # Identique au notebook 03
        self.model = SentenceTransformer(embedding_model)
        self.client = chromadb.PersistentClient(path=chroma_path)
        self.collection = self.client.get_collection(name=collection_name)

    def count(self) -> int:
        return self.collection.count()

    def search(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
        min_similarity: float = 0.0,
    ) -> list[TicketMatch]:
        # 1. Embedding du nouveau ticket
        query_embedding = self.model.encode([query])[0]

        # 2. Recherche des tickets similaires (filtre optionnel sur la catégorie)
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k,
            where={"category": category} if category else None,
        )

        # 3. Mise en forme (collection cosine -> similarité = 1 - distance)
        matches = [
            _to_match(ticket_id, metadata, 1 - distance)
            for ticket_id, metadata, distance in zip(
                results["ids"][0], results["metadatas"][0], results["distances"][0]
            )
        ]
        return [m for m in matches if m.similarity >= min_similarity]

    def get_ticket(self, ticket_id: str) -> TicketMatch | None:
        result = self.collection.get(ids=[str(ticket_id)])
        if not result["ids"]:
            return None
        return _to_match(result["ids"][0], result["metadatas"][0], 1.0)

    @staticmethod
    def build_context(matches: list[TicketMatch]) -> str:
        """Même format de contexte que dans le notebook 03."""
        context = ""
        for i, m in enumerate(matches):
            context += f"""
--- Historical Ticket {i + 1} ---

Title: {m.title}
Category: {m.category}
Type: {m.type}
Priority: {m.priority}
Solution: {m.solution}
Tags: {m.tags}
"""
        return context


@lru_cache(maxsize=1)
def get_retriever() -> TicketRetriever:
    """Singleton : le modèle et la base ne sont chargés qu'une fois par processus."""
    return TicketRetriever(
        chroma_path=settings.chroma_path,
        collection_name=settings.chroma_collection,
        embedding_model=settings.embedding_model,
    )
