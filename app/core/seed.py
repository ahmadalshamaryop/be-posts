import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.enums import Role, UserStatus
from app.model.categoriesModel import Categories
from app.model.postsModel import Posts
from app.model.usersModel import Users

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def seed_database(db: Session) -> None:
    admin = db.scalar(
        select(Users)
        .where(Users.role == Role.ADMIN, Users.status == UserStatus.APPROVED)
        .order_by(Users.id)
        .limit(1)
    )
    if admin is None:
        raise RuntimeError(
            "An approved admin account is required before seeding posts"
        )

    categories = json.loads(
        (DATA_DIR / "categories.json").read_text(encoding="utf-8")
    )["categories"]
    existing_category_names = set(db.scalars(select(Categories.name)).all())
    db.add_all(
        [
            Categories(name=category["name"])
            for category in categories
            if category["name"] not in existing_category_names
        ]
    )
    db.flush()

    posts = json.loads((DATA_DIR / "posts.json").read_text(encoding="utf-8"))[
        "posts"
    ]
    existing_post_titles = set(db.scalars(select(Posts.title)).all())
    db.add_all(
        [
            Posts(
                title=post["title"],
                category=post["category"],
                body=post["body"],
                cover_image=post["cover_image"],
                user_id=admin.id,
            )
            for post in posts
            if post["title"] not in existing_post_titles
        ]
    )

    db.commit()
