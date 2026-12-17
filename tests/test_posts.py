 

def test_get_post_by_id(client):
    res = client.get("/api/posts/3")

    assert res.status_code == 200
    assert res.json() == {
  "id": 3,
  "title": "Testing forms the way users use them",
  "category": "Testing",
  "body": "Stop testing state and start testing what people see. Find inputs by their label, type like a user, click the button and check the message on screen. Your tests get shorter and catch real bugs.",
  "author_id": 3,
  "cover_image": "https://picsum.photos/seed/3/800/400",
  "author": {
    "name": "Sophia Brown",
    "role": "QA engineer",
    "id": 3,
    "postsCount": 0
  }
}

def test_get_all_posts(client):
    res = client.get("api/posts")

    data = res.json()
    dataLen = len(data)
    assert res.status_code == 200
    
    assert dataLen >= 1



def test_get_all_posts_for_author2(client):
    res = client.get("api/posts/?author_id=2")

    data = res.json()
    dataLen = data["total"]

    assert res.status_code == 200
    assert dataLen == 4


