"""Shared fixtures. Tests never call Ollama: the model functions are replaced here."""
import re

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from forest_ai.db.session import engine
from forest_ai.main import app
from forest_ai.services.analysis import EntryAnalysis

PASSWORD = "password123"


def fake_vector(text_value: str) -> list[float]:
    """768-dim vector: 'proud' texts point one way, everything else the other."""
    first = 1.0 if "proud" in text_value else -1.0
    return [first] + [0.0] * 767


def fake_analysis(content: str) -> EntryAnalysis:
    """Deterministic stand-in for the model. Put 'mood=N' in a test entry to set its score."""
    match = re.search(r"mood=(\d+)", content)
    score = int(match.group(1)) if match else 5
    return EntryAnalysis(
        mood_score=score,
        mood_label="positive" if score >= 6 else "negative",
        emotions=["calm"] if score >= 6 else ["worried"],
        topics=["work"] if "work" in content else ["life"],
        summary="A short test summary.",
        what_to_change=["take a short walk"] if score <= 4 else [],
        what_to_keep=["time outdoors"] if score >= 7 else [],
    )


@pytest.fixture(autouse=True)
def clean_db():
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE users, entries, journals RESTART IDENTITY CASCADE"))
    yield


@pytest.fixture(autouse=True)
def fake_ai(monkeypatch):
    monkeypatch.setattr("forest_ai.services.embeddings.embed_text", fake_vector)
    monkeypatch.setattr("forest_ai.routers.search.embed_text", fake_vector)
    monkeypatch.setattr("forest_ai.routers.entries.analyze_entry", fake_analysis)
    monkeypatch.setattr("forest_ai.routers.insights.write_weekly_narrative",
                        lambda stats: "A test weekly reflection.")
    monkeypatch.setattr("forest_ai.routers.reflections.generate_reflection",
                        lambda context: "What stood out to you this week?")


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def auth(client):
    """Returns a function that registers and logs in a user, giving auth headers."""
    def _headers(email: str) -> dict[str, str]:
        client.post("/auth/register", json={"email": email, "password": PASSWORD})
        login = client.post("/auth/token",
                            data={"username": email, "password": PASSWORD})
        return {"Authorization": f"Bearer {login.json()['access_token']}"}
    return _headers
