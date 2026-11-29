# src/forest_ai/services/analysis.py
"""Turns a journal entry into structured insight using the local model."""
import json
import re

import httpx2
from pydantic import BaseModel, Field, ValidationError

from forest_ai.core.config import get_settings


class AnalysisError(Exception):
    pass


class EntryAnalysis(BaseModel):
    mood_score: int = Field(ge=1, le=10)
    mood_label: str = Field(max_length=40)
    emotions: list[str] = Field(default_factory=list, max_length=6)
    topics: list[str] = Field(default_factory=list, max_length=6)
    summary: str = Field(max_length=400)
    what_to_change: list[str] = Field(default_factory=list, max_length=3)
    what_to_keep: list[str] = Field(default_factory=list, max_length=3)


ENTRY_PROMPT = """You analyze one personal journal entry. Infer the writer's mood from the text alone.
Return ONLY a JSON object with exactly these keys:
- "mood_score": integer 1 (very negative) to 10 (very positive)
- "mood_label": one or two words, e.g. "anxious", "content", "mixed"
- "emotions": up to 6 short emotion words
- "topics": up to 6 short topic words, e.g. "work", "sleep", "family"
- "summary": one or two sentences saying what the entry is about
- "what_to_change": up to 3 gentle, concrete suggestions. Use [] if the mood is positive or neutral.
- "what_to_keep": up to 3 things that went well or helped. Use [] if none.
Do not diagnose. Do not give medical or clinical advice. Output JSON only, no markdown."""

WEEKLY_PROMPT = """You write a short weekly reflection for a journal writer. You receive
computed statistics about their week as JSON. Use only those numbers and themes; do not invent events.
Write 4 to 6 sentences of plain prose covering: the average mood, what changed compared with the
previous week, the main recurring topics and emotions, and one or two things to keep and one to change.
Do not diagnose. Do not give medical advice."""


def _ollama_generate(system: str, prompt: str, json_mode: bool, num_predict: int) -> str:
    settings = get_settings()
    payload = {
        "model": settings.ollama_model,
        "system": system,
        "prompt": prompt,
        "stream": False,
        "options": {"num_predict": num_predict, "temperature": 0.2},
    }
    if json_mode:
        payload["format"] = "json"
    try:
        response = httpx2.post(
            f"{settings.ollama_base_url}/api/generate", json=payload, timeout=120.0
        )
        response.raise_for_status()
    except httpx2.HTTPError as exc:
        raise AnalysisError("Local model is unavailable") from exc
    text = response.json().get("response", "").strip()
    if not text:
        raise AnalysisError("Local model returned an empty response")
    return text


def _extract_json(text: str) -> dict:
    # Tolerate stray code fences or chatter around the JSON object
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise AnalysisError("No JSON object in model output")
    return json.loads(match.group(0))


def analyze_entry(content: str, max_attempts: int = 2) -> EntryAnalysis:
    """Infer mood and insight from one entry. Retries once on malformed output."""
    last_error: Exception | None = None
    for _ in range(max_attempts):
        raw = _ollama_generate(ENTRY_PROMPT, content, json_mode=True, num_predict=400)
        try:
            return EntryAnalysis(**_extract_json(raw))
        except (ValueError, ValidationError, AnalysisError) as exc:
            last_error = exc
    raise AnalysisError(f"Could not parse analysis: {last_error}")


def write_weekly_narrative(stats: dict) -> str:
    return _ollama_generate(
        WEEKLY_PROMPT, json.dumps(stats), json_mode=False, num_predict=400
    )
