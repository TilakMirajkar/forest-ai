"""Unit tests for the model output parsing. The model call itself is replaced."""
import httpx2
import pytest

from forest_ai.services import analysis
from forest_ai.services.analysis import AnalysisError, analyze_entry

VALID = ('{"mood_score": 7, "mood_label": "content", "emotions": ["calm"], '
         '"topics": ["family"], "summary": "A quiet evening.", '
         '"what_to_change": [], "what_to_keep": ["dinner together"]}')


def test_parses_valid_json(monkeypatch):
    monkeypatch.setattr(analysis, "_ollama_generate", lambda *a, **k: VALID)

    result = analyze_entry("Dinner with family")

    assert result.mood_score == 7
    assert result.what_to_keep == ["dinner together"]


def test_extracts_json_wrapped_in_code_fences(monkeypatch):
    fenced = f"```json\n{VALID}\n```"
    monkeypatch.setattr(analysis, "_ollama_generate", lambda *a, **k: fenced)

    assert analyze_entry("text").mood_score == 7


def test_retries_once_after_bad_output(monkeypatch):
    replies = iter(["not json at all", VALID])
    calls = []

    def _fake(*args, **kwargs):
        calls.append(1)
        return next(replies)

    monkeypatch.setattr(analysis, "_ollama_generate", _fake)

    assert analyze_entry("text").mood_score == 7
    assert len(calls) == 2


def test_gives_up_after_repeated_bad_output(monkeypatch):
    monkeypatch.setattr(analysis, "_ollama_generate", lambda *a, **k: "{broken")

    with pytest.raises(AnalysisError):
        analyze_entry("text")


def test_rejects_out_of_range_score(monkeypatch):
    bad = VALID.replace('"mood_score": 7', '"mood_score": 11')
    monkeypatch.setattr(analysis, "_ollama_generate", lambda *a, **k: bad)

    with pytest.raises(AnalysisError):
        analyze_entry("text")


def test_model_unreachable_raises_analysis_error(monkeypatch):
    def _refuse(url, **kwargs):
        raise httpx2.ConnectError("connection refused")

    monkeypatch.setattr(analysis.httpx2, "post", _refuse)

    with pytest.raises(AnalysisError, match="unavailable"):
        analysis._ollama_generate("sys", "prompt", json_mode=True, num_predict=10)


def test_empty_model_reply_raises(monkeypatch):
    class _Resp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"response": "   "}

    monkeypatch.setattr(analysis.httpx2, "post", lambda url, **kw: _Resp())

    with pytest.raises(AnalysisError, match="empty"):
        analysis._ollama_generate("sys", "prompt", json_mode=False, num_predict=10)


def test_json_mode_sends_format_flag(monkeypatch):
    sent = {}

    class _Resp:
        def raise_for_status(self):
            return None

        def json(self):
            return {"response": "{}"}

    def _capture(url, json, **kwargs):
        sent.update(json)
        return _Resp()

    monkeypatch.setattr(analysis.httpx2, "post", _capture)
    analysis._ollama_generate("sys", "prompt", json_mode=True, num_predict=10)

    assert sent["format"] == "json"
