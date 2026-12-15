import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.model.authorsModel import Authors
from app.model.categoriesModel import Categories
from app.model.postsModel import Posts

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def seed_database(db: Session) -> None:
    has_authors = db.scalar(select(Authors.id).limit(1)) is not None
    has_categories = db.scalar(select(Categories.id).limit(1)) is not None
    has_posts = db.scalar(select(Posts.id).limit(1)) is not None
    if has_authors or has_categories or has_posts:
        return

    authors_data = json.loads((DATA_DIR / "authors.json").read_text(encoding="utf-8"))[
        "authors"
    ]
    categories_data = json.loads(
        (DATA_DIR / "categories.json").read_text(encoding="utf-8")
    )["categories"]
    posts_data = json.loads((DATA_DIR / "posts.json").read_text(encoding="utf-8"))[
        "posts"
    ]

    authors_by_source_id = {
        author_data["id"]: Authors(
            name=author_data["name"],
            role=author_data["role"],
        )
        for author_data in authors_data
    }
    categories_by_name = {
        category_data["name"]: Categories(name=category_data["name"])
        for category_data in categories_data
    }
    db.add_all([*authors_by_source_id.values(), *categories_by_name.values()])
    db.flush()

    db.add_all(
        [
            Posts(
                title=post_data["title"],
                category=post_data["category"],
                body=post_data["body"],
                cover_image=post_data["cover_image"],
                author_id=authors_by_source_id[post_data["author_id"]].id,
            )
            for post_data in posts_data
        ]
    )
    db.commit()
