"""Étape 3 : teste l'agent en console, sans interface.

Depuis backend/ (Ollama doit tourner) :
    python -m scripts.test_agent "Je n'arrive pas à me connecter au VPN"
"""

import sys

from app.agent import SupportDeps, support_agent
from app.rag import get_retriever

question = " ".join(sys.argv[1:]) or "I cannot connect to the VPN"
result = support_agent.run_sync(question, deps=SupportDeps(retriever=get_retriever()))

# Affiche les appels d'outils pour vérifier que le LLM utilise bien le RAG
for message in result.all_messages():
    for part in message.parts:
        if part.part_kind == "tool-call":
            print(f"[tool-call] {part.tool_name}({part.args})")

print("\n--- Réponse ---")
print(result.output)
