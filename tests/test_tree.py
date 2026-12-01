def test_tree_is_thirsty_without_entries(client, auth):
    headers = auth("tree1@example.com")

    body = client.get("/tree", headers=headers).json()

    assert body["stage"] == "Seed"
    assert body["health_label"] == "thirsty"


def test_happy_writing_makes_tree_thrive(client, auth):
    headers = auth("tree2@example.com")
    client.post("/entries", json={"content": "great day mood=9"}, headers=headers)

    body = client.get("/tree", headers=headers).json()

    assert body["days_written"] == 1
    assert body["health"] == 0.9
    assert body["health_label"] == "thriving"