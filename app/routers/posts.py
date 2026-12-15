from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.postSchema import PostCreate, PostPage, PostRead, PostUpdate
from app.services.postsService import (
    create_post,
    delete_post,
    find_post_by_id,
    get_posts,
    update_post,
)

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("/", response_model=PostPage)
def read_posts(
    db: Annotated[Session, Depends(get_db)],
    q: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, min_length=1, max_length=100),
    author_id: int | None = Query(default=None, ge=1),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
) -> PostPage:
    items, total = get_posts(
        db,
        query=q,
        category=category,
        author_id=author_id,
        page=page,
        page_size=page_size,
    )
    return PostPage(items=items, total=total, page=page, page_size=page_size)


@router.post("/", response_model=PostRead, status_code=201)
def add_post(
    post: PostCreate,
    db: Annotated[Session, Depends(get_db)],
) -> PostRead:
    return create_post(db, post)


@router.get("/{post_id}", response_model=PostRead)
def get_one_post(
    post_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> PostRead:
    return find_post_by_id(db, post_id)


@router.patch("/{post_id}", response_model=PostRead)
def edit_post(
    post_id: int,
    post: PostUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> PostRead:
    return update_post(db, post_id, post)


@router.delete("/{post_id}", status_code=204)
def remove_post(
    post_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    delete_post(db, post_id)
