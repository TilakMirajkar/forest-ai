def test_book_finishes_and_next_entry_starts_new_book(client, auth):
    headers = auth("book@example.com")
    created = client.post("/journals", json={"name": "Small book", "page_limit": 5},
                          headers=headers)
    assert created.status_code == 201

    pages = [
        client.post("/entries", json={"content": f"p{i}"}, headers=headers).json()
        for i in range(1, 6)
    ]
    assert [p["page_number"] for p in pages] == [1, 2, 3, 4, 5]
    assert len({p["journal_id"] for p in pages}) == 1

    assert client.get("/journals/current", headers=headers).status_code == 404

    sixth = client.post("/entries", json={"content": "p6"}, headers=headers).json()
    assert sixth["page_number"] == 1
    assert sixth["journal_id"] != pages[0]["journal_id"]


def test_cannot_open_two_books_at_once(client, auth):
    headers = auth("twobooks@example.com")
    client.post("/journals", json={"name": "One"}, headers=headers)

    response = client.post("/journals", json={"name": "Two"}, headers=headers)

    assert response.status_code == 409