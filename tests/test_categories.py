def test_list_categories_returns_seeded_categories(client):
    response = client.get("/api/categories/")

    assert response.status_code == 200
    assert len(response.json()) == 9


def test_get_category_by_id_is_public(client):
    response = client.get("/api/categories/1")

    assert response.status_code == 200
    assert response.json() == {"id": 1, "name": "CSS"}


def test_get_missing_category_returns_404(client):
    response = client.get("/api/categories/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Category not found"}


def test_create_category_requires_admin(client, seed):
    response = client.post(
        "/api/categories/",
        json={"name": "C++"},
        headers=seed["admin_headers"],
    )

    assert response.status_code == 201
    assert response.json() == {"id": 10, "name": "C++"}


def test_create_duplicate_category_is_case_insensitive(client, seed):
    response = client.post(
        "/api/categories/",
        json={"name": "css"},
        headers=seed["admin_headers"],
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Category name already exists"}


def test_create_category_rejects_non_admin(client, seed):
    response = client.post(
        "/api/categories/",
        json={"name": "C++"},
        headers=seed["user_headers"],
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Admin access required"}


def test_delete_category_with_posts_returns_conflict(client, seed):
    response = client.delete(
        "/api/categories/5",
        headers=seed["admin_headers"],
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Category cannot be deleted while posts reference it"
    }


def test_delete_category_without_posts(client, seed):
    response = client.delete(
        "/api/categories/9",
        headers=seed["admin_headers"],
    )

    assert response.status_code == 204
    assert response.content == b""
