"""OpenAI cooking assistant with opt-in, browser-isolated Hindsight memory."""
from __future__ import annotations

import hashlib
import logging
import os
from functools import lru_cache

from dotenv import load_dotenv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env", override=False)
log = logging.getLogger(__name__)


class AssistantConfigurationError(RuntimeError):
    pass


def integration_status():
    return {
        "openai_configured": bool(os.getenv("OPENAI_API_KEY", "").strip()),
        "hindsight_configured": bool(os.getenv("HINDSIGHT_API_KEY", "").strip()),
        "model": os.getenv("HOMECOOK_LLM_MODEL", "gpt-4o-mini"),
    }


def _bank_id(user_id: str) -> str:
    # Separate Hindsight bank per browser profile so anonymous visitors cannot
    # recall another visitor's cooking history.
    base = os.getenv("HINDSIGHT_BANK_ID", "ai home chef india").strip()
    suffix = hashlib.sha256(user_id.encode("utf-8")).hexdigest()[:16]
    slug = "".join(ch.lower() if ch.isalnum() else "-" for ch in base).strip("-")
    return f"{slug[:32]}-{suffix}"


@lru_cache(maxsize=1)
def _openai():
    from openai import OpenAI
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise AssistantConfigurationError(
            "The AI assistant is not connected yet. Add OPENAI_API_KEY in Render → Environment."
        )
    kwargs = {"api_key": key, "timeout": float(os.getenv("OPENAI_TIMEOUT_SECONDS", "45"))}
    base_url = os.getenv("OPENAI_BASE_URL", "").strip()
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAI(**kwargs)


@lru_cache(maxsize=1)
def _hindsight():
    key = os.getenv("HINDSIGHT_API_KEY", "").strip()
    if not key:
        return None
    from hindsight_client import Hindsight
    return Hindsight(
        base_url=os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.ai").rstrip("/"),
        api_key=key,
        timeout=float(os.getenv("HINDSIGHT_TIMEOUT_SECONDS", "30")),
    )


def _recipe_context(question: str) -> str:
    from recipes import RECIPES
    tokens = {x for x in question.lower().replace(",", " ").split() if len(x) > 2}
    ranked = []
    for recipe in RECIPES:
        haystack = " ".join([
            recipe["name"], recipe["region"], recipe["category"],
            recipe["description"], *recipe["ingredients"]
        ]).lower()
        score = sum(token in haystack for token in tokens)
        if score:
            ranked.append((score, recipe))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return "\n\n".join(
        f'{r["name"]} ({r["region"]}, {r["time"]})\n'
        f'Ingredients: {", ".join(r["ingredients"])}\n'
        f'Steps: {"; ".join(r["steps"])}'
        for _, r in ranked[:4]
    )


def answer_question(question: str, user_id: str, remember: bool = False) -> dict:
    question = (question or "").strip()
    if not question:
        raise ValueError("Please enter a cooking question.")
    if remember and not user_id:
        raise ValueError("Refresh the page and try again to enable private memory.")

    memories = []
    memory_saved = False
    hindsight = _hindsight() if remember else None
    bank = _bank_id(user_id) if remember else None

    if remember and hindsight:
        try:
            hindsight.create_bank(
                bank_id=bank,
                name="AI HomeChef India",
                background="Private cooking preferences and opted-in cooking conversations for one browser profile."
            )
        except Exception:
            # The bank normally already exists after the first request.
            pass
        try:
            recalled = hindsight.recall(
                bank_id=bank,
                query=question,
                budget="low",
                max_tokens=1200,
            )
            memories = [str(item.text) for item in (recalled.results or []) if getattr(item, "text", None)]
        except Exception:
            log.exception("Hindsight recall failed; continuing without memory.")

    memory_text = "\n".join(f"- {item}" for item in memories) or "No relevant saved memories."
    recipes = _recipe_context(question) or "No close match in the starter recipe catalogue."
    prompt = (
        "You are AI HomeChef India, a friendly and careful Indian cooking assistant. "
        "Give practical ingredients, quantities, and numbered steps. Use the supplied recipes "
        "when relevant. Ask a brief question if essential details are missing. Do not invent "
        "medical or nutrition claims. For allergies or medical diets, advise qualified review. "
        "Never claim a human chef is connected.\n\n"
        f"User question: {question}\n\n"
        f"Opt-in memories for this browser only: {memory_text}\n\n"
        f"Local recipe catalogue: {recipes}"
    )
    response = _openai().chat.completions.create(
        model=os.getenv("HOMECOOK_LLM_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "Answer in clear, natural English unless the user requests another language."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.4,
        max_tokens=750,
    )
    answer = (response.choices[0].message.content or "").strip()
    if not answer:
        raise RuntimeError("The AI model returned an empty answer. Please try again.")

    if remember and hindsight:
        try:
            hindsight.retain(
                bank_id=bank,
                content=f"User asked: {question}\nAI HomeChef answered: {answer}",
                context="AI HomeChef India conversation; browser owner explicitly opted into memory.",
                retain_async=True,
            )
            memory_saved = True
        except Exception:
            log.exception("Hindsight retain failed; answer was still delivered.")

    return {"answer": answer, "memory_saved": memory_saved, "memories_used": len(memories)}
