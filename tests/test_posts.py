def test_get_post_includes_its_user_and_category(client, seed):
    response = client.get("/api/posts/3")

    assert response.status_code == 200
    post = response.json()
    assert post["id"] == 3
    assert post["title"] == "Testing forms the way users use them"
    assert post["category"] == "Testing"
    assert post["user_id"] == seed["admin"].id
    assert post["user"] == {
        "id": seed["admin"].id,
        "name": "Test Admin",
        "username": "test-admin",
        "role": 2,
        "status": 1,
    }


def test_list_posts_can_filter_by_user_and_category(client, seed):
    response = client.get(
        "/api/posts/",
        params={"user_id": seed["admin"].id, "category": "testing"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert all(post["user_id"] == seed["admin"].id for post in data["items"])
    assert all(post["category"] == "Testing" for post in data["items"])


def test_create_post_resolves_user_and_category_case_insensitively(client, seed):
    response = client.post(
        "/api/posts/",
        json={
            "title": "New post",
            "category": "cSs",
            "body": "Post body",
            "user_id": seed["user"].id,
        },
    )

    assert response.status_code == 201
    post = response.json()
    assert post["category"] == "CSS"
    assert post["user_id"] == seed["user"].id
    assert post["user"]["username"] == "test-user"


def test_create_post_rejects_unknown_user_and_category(client, seed):
    missing_user = client.post(
        "/api/posts/",
        json={
            "title": "New post",
            "category": "CSS",
            "body": "Post body",
            "user_id": 999,
        },
    )
    missing_category = client.post(
        "/api/posts/",
        json={
            "title": "New post",
            "category": "Unknown",
            "body": "Post body",
            "user_id": seed["user"].id,
        },
    )

    assert missing_user.status_code == 404
    assert missing_user.json() == {"detail": "User not found"}
    assert missing_category.status_code == 422
    assert missing_category.json() == {"detail": "Category not found"}


def test_update_post_changes_user_and_category(client, seed):
    response = client.patch(
        "/api/posts/1",
        json={"user_id": seed["user"].id, "category": "python"},
    )

    assert response.status_code == 200
    post = response.json()
    assert post["user_id"] == seed["user"].id
    assert post["user"]["username"] == "test-user"
    assert post["category"] == "Python"


def test_delete_post(client):
    response = client.delete("/api/posts/1")

    assert response.status_code == 204
    assert response.content == b""


def test_get_missing_post_returns_404(client):
    response = client.get("/api/posts/9251")

    assert response.status_code == 404
    assert response.json() == {"detail": "Post not found"}
