from fastapi import HTTPException
from sqlalchemy import select,func
from sqlalchemy.orm import Session

from app.model.authorsModel import Authors
from app.model.postsModel import Posts
from app.schemas.authorSchema import AuthorCreate, AuthorUpdate,AuthorRead


def find_author_by_id(db: Session, author_id: int) -> AuthorRead:
    author = db.get(Authors, author_id)

    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")

    postsCount = db.scalar(
            select(func.count()).select_from(Posts).where(Posts.author_id == author_id)
        ) or 0
    
    author.postsCount = postsCount

    return author


def get_all_authors(db: Session) -> list[Authors]:
    stmt = (
        select(Authors, func.count(Posts.id).label("postsCount"))
        .outerjoin(Posts, Posts.author_id == Authors.id)
        .group_by(Authors.id)
        .order_by(Authors.id)
    )

    authors = []
    for author, posts_count in db.execute(stmt).all():
        author.postsCount = posts_count
        authors.append(author)

    return authors

def create_author(db: Session, author_data: AuthorCreate) -> Authors:
    author = Authors(**author_data.model_dump())
    db.add(author)
    db.commit()
    db.refresh(author)
    return author


def update_author(
    db: Session,
    author_id: int,
    author_data: AuthorUpdate,
) -> Authors:
    author = find_author_by_id(db, author_id)
    for field, value in author_data.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(author, field, value)
    db.commit()
    db.refresh(author)
    return author


def delete_author(db: Session, author_id: int) -> None:
    author = find_author_by_id(db, author_id)
    if db.scalar(select(Posts.id).where(Posts.author_id == author_id).limit(1)):
        raise HTTPException(
            status_code=409,
            detail="Author cannot be deleted while posts reference it",
        )
    db.delete(author)
    db.commit()
