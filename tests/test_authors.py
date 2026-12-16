# def test_welcome_returns_message(client):
#     res = client.get("/")

#     assert res.status_code == 200
#     assert res.json() == {"message": "hello world"}


def test_list_authors_returns_seeded_authors(client):
    res = client.get("/api/authors/")

    assert res.status_code == 200
    authors = res.json()
    assert len(authors) == 4
    assert authors[0] == {
        "id": 1,
        "name": "Emily Johnson",
        "role": "Frontend developer",
        "postsCount": 6,
    }


def test_get_author_by_id(client):
    res = client.get("/api/authors/1")

    assert res.status_code == 200
    assert res.json() == {
        "id": 1,
        "name": "Emily Johnson",
        "role": "Frontend developer",
        "postsCount": 6,
    }


def test_get_missing_author_returns_404(client):
    res = client.get("/api/authors/999")

    assert res.status_code == 404
    assert res.json() == {"detail": "Author not found"}


def test_create_author(client):
    res = client.post(
        "/api/authors/",
        json={"name": "Ada Lovelace", "role": "Software engineer"},
    )

    assert res.status_code == 201
    assert res.json() == {
        "id": 5,
        "name": "Ada Lovelace",
        "role": "Software engineer",
        "postsCount": 0,
    }


def test_update_author(client):
    res = client.patch(
        "/api/authors/1",
        json={"role": "Senior frontend developer"},
    )

    assert res.status_code == 200
    assert res.json()["role"] == "Senior frontend developer"


def test_delete_author_with_posts_returns_409(client):
    res = client.delete("/api/authors/1")

    assert res.status_code == 409
    assert res.json() == {
        "detail": "Author cannot be deleted while posts reference it"
    }


def test_delete_author_without_posts(client):
    client.post(
        "/api/authors/",
        json={"name": "Ada Lovelace", "role": "Software engineer"},
    )
    res = client.delete("/api/authors/5")

    assert res.status_code == 204
    assert res.content == b""