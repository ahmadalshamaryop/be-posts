 

def test_get_category_by_id(client):
    res = client.get("/api/categories/1")

    assert res.status_code == 200
    assert res.json() == {
        "id": 1,
        "name": "CSS",
    }


def test_get_missing_author_returns_404(client):
    res = client.get("/api/categories/999")

    assert res.status_code == 404
    assert res.json() == {"detail": "Category not found"}


def test_category_create(client):
    res = client.post(
        "/api/categories/",
        json={"name": "C++"},
    )

    assert res.status_code == 201
    assert res.json() == {
        "id": 10,
        "name": "C++",
    }


def test_delete_category_with_posts(client):

    res = client.delete("/api/categories/5")

    assert res.status_code == 409

 
def test_delete_category(client):
    res = client.delete("/api/categories/9")

    assert res.status_code == 204
  