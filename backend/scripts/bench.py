"""Mesure le temps de réponse de l'agent, étape par étape.

Depuis backend/ :
    python -m scripts.bench
"""

import os
import time

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")

from app.agent import SupportDeps, support_agent  # noqa: E402
from app.rag import get_retriever  # noqa: E402

QUESTIONS = [
    "Je n'arrive pas à me connecter au VPN.",
    "Ma messagerie ne fonctionne plus, je ne reçois plus d'emails.",
]

t = time.perf_counter()
retriever = get_retriever()
print(f"Chargement modèle d'embeddings + ChromaDB : {time.perf_counter() - t:.1f}s")

t = time.perf_counter()
retriever.search("cannot connect to VPN", top_k=5)
print(f"Recherche vectorielle seule               : {(time.perf_counter() - t) * 1000:.0f} ms")

for q in QUESTIONS:
    t = time.perf_counter()
    result = support_agent.run_sync(q, deps=SupportDeps(retriever=retriever))
    total = time.perf_counter() - t

    requests = [m for m in result.all_messages() if m.kind == "response"]
    usage = result.usage
    print(f"\nQ: {q}")
    print(f"  Total                : {total:.1f}s")
    print(f"  Appels au LLM        : {len(requests)}")
    print(f"  Tokens en entrée     : {usage.input_tokens}")
    print(f"  Tokens générés       : {usage.output_tokens}")
    print(f"  Réponse ({len(result.output)} car.) : {result.output[:160]!r}")
