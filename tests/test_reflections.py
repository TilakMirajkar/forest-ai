from forest_ai.services.ai import AIServiceError


def test_reflection_returns_question(client, auth):
    headers = auth("ref1@example.com")
    client.post("/entries", json={"content": "Long walk today mood=7"}, headers=headers)

    response = client.post("/reflections", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["question"] == "What stood out to you this week?"
    assert body["based_on_entries"] == 1


def test_reflection_without_entries_returns_404(client, auth):
    headers = auth("ref2@example.com")

    assert client.post("/reflections", headers=headers).status_code == 404


def test_model_outage_returns_503(client, auth, monkeypatch):
    def _broken(context: str) -> str:
        raise AIServiceError("Local model is unavailable")

    monkeypatch.setattr("forest_ai.routers.reflections.generate_reflection", _broken)
    headers = auth("ref3@example.com")
    client.post("/entries", json={"content": "Some thoughts"}, headers=headers)

    assert client.post("/reflections", headers=headers).status_code == 503


def test_context_includes_only_own_entries(client, auth, monkeypatch):
    captured = {}

    def _capture(context: str) -> str:
        captured["context"] = context
        return "A question?"

    monkeypatch.setattr("forest_ai.routers.reflections.generate_reflection", _capture)
    alice = auth("ref4@example.com")
    bob = auth("ref5@example.com")
    client.post("/entries", json={"content": "Alice secret"}, headers=alice)
    client.post("/entries", json={"content": "Bob secret"}, headers=bob)

    client.post("/reflections", headers=alice)

    assert "Alice secret" in captured["context"]
    assert "Bob secret" not in captured["context"]
