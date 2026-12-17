from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.model.usersModel import Users
from app.model.categoriesModel import Categories
from app.model.postsModel import Posts
from app.schemas.postSchema import PostCreate, PostUpdate



#helpers
def _post_query():
    return select(Posts).options(
        selectinload(Posts.user),
        selectinload(Posts.category_record),
    )

def _resolve_user(db: Session, user_id: int) -> Users:
    user = db.get(Users, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def _resolve_category(db: Session, name: str) -> Categories:
    category = db.scalar(
        select(Categories).where(func.lower(Categories.name) == name.lower())
    )
    if category is None:
        raise HTTPException(status_code=422, detail="Category not found")
    return category


def find_post_by_id(db: Session, post_id: int) -> Posts:
    post = db.scalar(_post_query().where(Posts.id == post_id))
    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


def get_posts(
    db: Session,
    *,
    query: str | None,
    category: str | None,
    user_id: int | None,
    page: int,
    page_size: int,
) -> tuple[list[Posts], int]:
    filters = []
    if query:
        filters.append(Posts.title.ilike(f"%{query}%"))
    if category:
        filters.append(func.lower(Posts.category) == category.lower())
    if user_id is not None:
        filters.append(Posts.user_id == user_id)

    total = db.scalar(
        select(func.count()).select_from(Posts).where(*filters)
    ) or 0
    items = list(
        db.scalars(
            _post_query()
            .where(*filters)
            .order_by(Posts.id)
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()
    )
    return items, total


def create_post(db: Session, post_data: PostCreate) -> Posts:
    user = _resolve_user(db, post_data.user_id)
    category = _resolve_category(db, post_data.category)
    post = Posts(
        title=post_data.title,
        category=category.name,
        body=post_data.body,
        cover_image=post_data.cover_image,
        user_id=user.id,
    )
    db.add(post)
    db.commit()
    return find_post_by_id(db, post.id)


def update_post(db: Session, post_id: int, post_data: PostUpdate) -> Posts:
    post = find_post_by_id(db, post_id)
    updates = post_data.model_dump(exclude_unset=True)

    if "user_id" in updates:
        _resolve_user(db, updates["user_id"])
    if "category" in updates:
        updates["category"] = _resolve_category(db, updates["category"]).name

    for field, value in updates.items():
        setattr(post, field, value)
    db.commit()
    return find_post_by_id(db, post_id)


def delete_post(db: Session, post_id: int) -> None:
    post = find_post_by_id(db, post_id)
    db.delete(post)
    db.commit()
