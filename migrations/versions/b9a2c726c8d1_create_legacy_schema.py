"""Create the original posts schema when it does not exist yet.

Revision ID: b9a2c726c8d1
Revises:
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b9a2c726c8d1"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_table(table_name: str) -> bool:
    return sa.inspect(op.get_bind()).has_table(table_name)


def upgrade() -> None:
    if not _has_table("authors"):
        op.create_table(
            "authors",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("name", sa.String(length=100), nullable=False),
            sa.Column("role", sa.String(length=50), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_authors_id", "authors", ["id"], unique=False)
        op.create_index("ix_authors_role", "authors", ["role"], unique=False)

    if not _has_table("categories"):
        op.create_table(
            "categories",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("name", sa.String(length=100), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_categories_id", "categories", ["id"], unique=False)

    if not _has_table("posts"):
        op.create_table(
            "posts",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("title", sa.String(length=200), nullable=False),
            sa.Column("category", sa.String(length=100), nullable=False),
            sa.Column("body", sa.String(length=300), nullable=False),
            sa.Column("cover_image", sa.String(length=300), nullable=False),
            sa.Column("author_id", sa.Integer(), nullable=False),
            sa.ForeignKeyConstraint(["author_id"], ["authors.id"]),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_posts_id", "posts", ["id"], unique=False)


def downgrade() -> None:
    if _has_table("posts"):
        op.drop_table("posts")
    if _has_table("categories"):
        op.drop_table("categories")
    if _has_table("authors"):
        op.drop_table("authors")
