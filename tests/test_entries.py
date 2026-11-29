def _create(client, headers, content):
    return client.post("/entries", json={"content": content}, headers=headers)


def test_create_entry_gets_ai_mood_and_analysis(client, auth):
    headers = auth("eve@example.com")

    response = client.post("/entries", json={"content": "Good day at work mood=8"},
                           headers=headers)

    assert response.status_code == 201
    body = response.json()
    assert body["mood"] == 8
    assert body["analysis_status"] == "done"
    assert body["analysis"]["mood_label"] == "positive"
    assert body["analysis"]["what_to_keep"] == ["time outdoors"]
    assert body["analysis"]["topics"] == ["work"]


def test_client_cannot_set_mood(client, auth):
    headers = auth("mallory@example.com")

    response = client.post("/entries",
                           json={"content": "Rough day mood=2", "mood": 10},
                           headers=headers)

    assert response.status_code == 201
    assert response.json()["mood"] == 2  # the AI's score, not the client's 10


def test_negative_entry_gets_suggestions_to_change(client, auth):
    headers = auth("neg@example.com")

    body = _create(client, headers, "Terrible night mood=3").json()

    assert body["analysis"]["what_to_change"] == ["take a short walk"]
    assert body["analysis"]["what_to_keep"] == []


def test_entry_saves_even_when_model_fails(client, auth, monkeypatch):
    from forest_ai.services.analysis import AnalysisError

    def _down(content):
        raise AnalysisError("Local model is unavailable")

    monkeypatch.setattr("forest_ai.routers.entries.analyze_entry", _down)
    headers = auth("down@example.com")

    response = _create(client, headers, "Still saved")

    assert response.status_code == 201
    body = response.json()
    assert body["mood"] is None
    assert body["analysis"] is None
    assert body["analysis_status"] == "failed"


def test_update_content_reanalyzes(client, auth):
    headers = auth("frank@example.com")
    entry_id = _create(client, headers, "Original mood=4").json()["id"]

    response = client.patch(f"/entries/{entry_id}",
                            json={"content": "Better now mood=9"}, headers=headers)

    assert response.status_code == 200
    assert response.json()["content"] == "Better now mood=9"
    assert response.json()["mood"] == 9


def test_patch_ignores_client_mood(client, auth):
    headers = auth("pat@example.com")
    entry_id = _create(client, headers, "Steady mood=5").json()["id"]

    response = client.patch(f"/entries/{entry_id}", json={"mood": 1}, headers=headers)

    assert response.status_code == 200
    assert response.json()["mood"] == 5


def test_get_and_delete_entry(client, auth):
    headers = auth("grace@example.com")
    entry_id = _create(client, headers, "To delete").json()["id"]

    assert client.get(f"/entries/{entry_id}", headers=headers).status_code == 200
    assert client.delete(f"/entries/{entry_id}", headers=headers).status_code == 204
    assert client.get(f"/entries/{entry_id}", headers=headers).status_code == 404


def test_users_cannot_access_each_others_entries(client, auth):
    owner = auth("owner@example.com")
    intruder = auth("intruder@example.com")
    entry_id = _create(client, owner, "Private").json()["id"]

    assert client.get(f"/entries/{entry_id}", headers=intruder).status_code == 404
    assert client.patch(f"/entries/{entry_id}", json={"content": "x"},
                        headers=intruder).status_code == 404
    assert client.delete(f"/entries/{entry_id}", headers=intruder).status_code == 404


def test_list_only_returns_own_entries(client, auth):
    alice = auth("alice2@example.com")
    bob = auth("bob2@example.com")
    _create(client, alice, "Alice 1")
    _create(client, alice, "Alice 2")
    _create(client, bob, "Bob 1")

    response = client.get("/entries", headers=alice)

    assert response.status_code == 200
    assert sorted(e["content"] for e in response.json()) == ["Alice 1", "Alice 2"]


def test_empty_content_is_rejected(client, auth):
    headers = auth("heidi@example.com")

    assert _create(client, headers, "").status_code == 422
