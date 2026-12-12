"""Agent PydanticAI de support IT.

Pipeline optimisé pour un LLM local sur CPU (un seul appel de rédaction) :
1. reformulation de la demande en requête de recherche anglaise (mini-appel, ~15 tokens générés) ;
2. recherche vectorielle avec le RAG existant (TicketRetriever, ~0,15 s) ;
3. rédaction de la réponse en un seul appel, les incidents similaires étant fournis
   dans les instructions (plus d'aller-retour d'appel d'outil).
"""

import asyncio
from dataclasses import dataclass, field

from pydantic_ai import Agent, RunContext
from pydantic_ai.messages import ModelRequest, UserPromptPart
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider
from pydantic_ai.settings import ModelSettings

from app.config import settings
from app.rag import TicketMatch, TicketRetriever

from .prompts import QUERY_PROMPT, SYSTEM_PROMPT


@dataclass
class SupportDeps:
    """Dépendances injectées à chaque requête."""

    retriever: TicketRetriever
    top_k: int = settings.top_k
    min_similarity: float = settings.min_similarity
    # Cache du contexte calculé pendant la requête (les instructions peuvent être réévaluées)
    _context_cache: dict[str, str] = field(default_factory=dict)


model = OllamaModel(
    settings.llm_model,
    provider=OllamaProvider(base_url=settings.ollama_base_url),
)

query_agent = Agent(
    model,
    instructions=QUERY_PROMPT,
    model_settings=ModelSettings(max_tokens=40, temperature=0),
)

support_agent = Agent(
    model,
    deps_type=SupportDeps,
    instructions=SYSTEM_PROMPT,
    model_settings=ModelSettings(max_tokens=settings.max_answer_tokens, temperature=0.2),
)


def _user_turns(ctx: RunContext[SupportDeps]) -> list[str]:
    """Messages de l'utilisateur dans la conversation (historique + message courant)."""
    turns = [
        part.content
        for message in ctx.messages
        if isinstance(message, ModelRequest)
        for part in message.parts
        if isinstance(part, UserPromptPart) and isinstance(part.content, str)
    ]
    if isinstance(ctx.prompt, str) and ctx.prompt and (not turns or turns[-1] != ctx.prompt):
        turns.append(ctx.prompt)
    return turns


def _format_context(matches: list[TicketMatch]) -> str:
    if not matches:
        return "KNOWLEDGE BASE: no similar resolved incident was found."
    lines = ["KNOWLEDGE BASE (resolved incidents, most similar first):"]
    for i, m in enumerate(matches, start=1):
        solution = m.solution[: settings.max_solution_chars].rstrip()
        if len(m.solution) > settings.max_solution_chars:
            solution += "…"
        lines.append(f"{i}. Problem: {m.title or m.category}\n   Resolution: {solution}")
    return "\n".join(lines)


async def _build_context(deps: SupportDeps, turns: list[str]) -> str:
    rewrite = await query_agent.run("\n".join(turns))
    query = rewrite.output.strip().strip('"').splitlines()[0] if rewrite.output.strip() else "NONE"
    if query.upper().startswith("NONE"):
        return "KNOWLEDGE BASE: not needed for this message."
    matches = await asyncio.to_thread(
        deps.retriever.search, query, top_k=deps.top_k, min_similarity=deps.min_similarity
    )
    return _format_context(matches)


@support_agent.instructions
async def knowledge_base(ctx: RunContext[SupportDeps]) -> str:
    """Ajoute aux instructions les incidents résolus les plus proches de la demande."""
    turns = _user_turns(ctx)[-3:]
    if not turns:
        return ""
    key = "\n".join(turns)
    if key not in ctx.deps._context_cache:
        ctx.deps._context_cache[key] = await _build_context(ctx.deps, turns)
    return ctx.deps._context_cache[key]
