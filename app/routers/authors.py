from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.schemas.authorSchema import AuthorCreate, AuthorRead, AuthorUpdate
from app.services.authorsService import (
    create_author,
    delete_author,
    find_author_by_id,
    get_all_authors,
    update_author,
)

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("/", response_model=list[AuthorRead])
def read_authors(db: Annotated[Session, Depends(get_db)]) -> list[AuthorRead]:
    return get_all_authors(db)


@router.post("/", response_model=AuthorRead, status_code=201)
def add_author(
    author: AuthorCreate,
    db: Annotated[Session, Depends(get_db)],
) -> AuthorRead:
    return create_author(db, author)


@router.get("/{author_id}", response_model=AuthorRead)
def get_one_author(
    author_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> AuthorRead:
    return find_author_by_id(db, author_id)


@router.patch("/{author_id}", response_model=AuthorRead)
def edit_author(
    author_id: int,
    author: AuthorUpdate,
    db: Annotated[Session, Depends(get_db)],
) -> AuthorRead:
    return update_author(db, author_id, author)


@router.delete("/{author_id}", status_code=204)
def remove_author(
    author_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> None:
    delete_author(db, author_id)
