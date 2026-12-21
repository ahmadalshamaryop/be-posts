def test_get_current_user(client, seed):
    response = client.get("/api/users/me", headers=seed["user_headers"])

    assert response.status_code == 200
    assert response.json() == {
        "id": seed["user"].id,
        "name": "Test User",
        "username": "test-user",
        "role": 1,
        "status": 1,
    }


def test_user_cannot_read_another_users_profile(client, seed):
    response = client.get(
        f"/api/users/{seed['admin'].id}",
        headers=seed["user_headers"],
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Not allowed"}


def test_signup_creates_pending_user_and_admin_can_approve(client, seed):
    signup = client.post(
        "/api/auth/signup",
        json={
            "name": "New User",
            "username": "new-user",
            "password": "valid-password",
        },
    )

    assert signup.status_code == 201
    new_user = signup.json()
    assert new_user["status"] == 0

    login_before_approval = client.post(
        "/api/auth/login",
        json={"username": "new-user", "password": "valid-password"},
    )
    assert login_before_approval.status_code == 403

    approval = client.post(
        f"/api/users/{new_user['id']}/approve",
        headers=seed["admin_headers"],
    )
    assert approval.status_code == 200
    assert approval.json()["status"] == 1

    login_after_approval = client.post(
        "/api/auth/login",
        json={"username": "new-user", "password": "valid-password"},
    )
    assert login_after_approval.status_code == 200
    assert login_after_approval.json()["token_type"] == "bearer"


def test_signup_rejects_duplicate_username(client):
    response = client.post(
        "/api/auth/signup",
        json={
            "name": "Duplicate User",
            "username": "test-user",
            "password": "valid-password",
        },
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Username already exists"}


def test_user_with_posts_cannot_be_deleted(client, seed):
    response = client.delete(
        f"/api/users/{seed['admin'].id}",
        headers=seed["admin_headers"],
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "User cannot be deleted while posts reference it"
    }
