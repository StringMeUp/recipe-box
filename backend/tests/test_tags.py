def test_tags_lists_the_five_tags_in_seed_order(client):
    response = client.get("/api/tags")

    assert response.status_code == 200
    body = response.json()
    assert [tag["name"] for tag in body] == [
        "Breakfast", "Main", "Starter", "Dessert", "Vegetarian"
    ]
    assert all(set(tag) == {"id", "name"} for tag in body)
    ids = [tag["id"] for tag in body]
    assert ids == sorted(ids)
