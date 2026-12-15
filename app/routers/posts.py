from fastapi import  APIRouter, Query, HTTPException
from pathlib import Path
import json

router = APIRouter(prefix="/posts", tags=["Posts"])


from app.schemas.postSchema import PostCreate, PostRead, PostPage, PostUpdate

BASE_DIR = Path(__file__).resolve().parent
POSTS_FILE = "app/data/posts.json"

with open(POSTS_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

posts = data["posts"]

# ----------authors
BASE_DIR = Path(__file__).resolve().parent
POSTS_FILE = "app/data/authors.json"

with open(POSTS_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

authors = data["authors"]


# find post by ID
def find_post_by_id(post_id: int):
    return next(
        (post for post in posts if post["id"] == post_id),
        None
    )


def find_author_by_id(author_id: int):
    return next(
        (author for author in authors if author["id"] == author_id),
        None
    )



#save posts to json file
def save_posts_to_file():
    with open(POSTS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            {"posts": posts},
            file,
            ensure_ascii=False,
            indent=4
        )


# get post by ID
@router.get("/{post_id}", response_model=PostRead)
def get_post(post_id: int):
    post = find_post_by_id(post_id)

    if post is None:
        raise HTTPException(status_code=404,detail="post not found")

    return post


# get all posts with filters and pagination

@router.get("/", response_model=PostPage)
def list_posts(
    q: str | None = None,
    category: str | None = None,
    author_id: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    filtered_posts = posts.copy()

    if q:
        filtered_posts = [
            post for post in filtered_posts
            if q.lower() in post["title"].lower()
        ]

    if category:
        filtered_posts = [
            post for post in filtered_posts
            if post["category"].lower() == category.lower()
        ]

    if author_id is not None:
        filtered_posts = [
            post for post in filtered_posts
            if post["author_id"] == author_id
        ]

    total = len(filtered_posts)

    start = (page - 1) * page_size
    end = start + page_size

    paginated_posts = filtered_posts[start:end]

    return {
        "items": paginated_posts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


# # create post
@router.post("/", response_model=PostRead, status_code=201)
def create_post(post: PostCreate):

    new_post_id = max((item["id"] for item in posts),) + 1
    author = find_author_by_id(post.author_id)

    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    new_post = {
        "id": new_post_id,
        "title": post.title,
        "category": post.category,
        "author_id": post.author_id,
        "cover_image": post.cover_image,
        "body": post.body,
        "author": author
    }

    posts.append(new_post)

    save_posts_to_file()

    return new_post


@router.patch("/{post_id}",  response_model=PostRead)
def update_post(post_id: int, post: PostUpdate):
    existing_post = find_post_by_id(post_id)

    if existing_post is None:
        raise HTTPException(status_code=404, detail="post not found")

    updated_data = post.model_dump(exclude_unset=True)

    for key, value in updated_data.items():
        existing_post[key] = value

    save_posts_to_file()


    return existing_post   


@router.delete("/{post_id}", status_code=204)
def delete_post(post_id: int):
    existing_post = find_post_by_id(post_id)

    if existing_post is None:
        raise HTTPException(status_code=404, detail="post not found")

    posts.remove(existing_post)

    save_posts_to_file()

    return None
