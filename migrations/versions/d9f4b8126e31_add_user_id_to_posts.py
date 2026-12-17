"""Add user ownership to posts.

Revision ID: d9f4b8126e31
Revises: 1ae9b30551f1
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d9f4b8126e31"
down_revision: Union[str, Sequence[str], None] = "1ae9b30551f1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _has_index(table_name: str, index_name: str) -> bool:
    return any(
        index["name"] == index_name
        for index in sa.inspect(op.get_bind()).get_indexes(table_name)
    )


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if not inspector.has_table("users"):
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("name", sa.String(length=200), nullable=False),
            sa.Column("username", sa.String(length=200), nullable=False),
            sa.Column("role", sa.Integer(), nullable=False),
            sa.Column("password", sa.String(length=300), nullable=False),
            sa.Column("status", sa.Integer(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("username"),
        )
        op.create_index("ix_users_id", "users", ["id"], unique=False)
        op.create_index("ix_users_role", "users", ["role"], unique=False)

    if not inspector.has_table("posts"):
        raise RuntimeError("The posts table must exist before adding user ownership")

    post_columns = {column["name"] for column in inspector.get_columns("posts")}
    if "user_id" not in post_columns:
        op.add_column("posts", sa.Column("user_id", sa.Integer(), nullable=True))

    posts = sa.Table("posts", sa.MetaData(), autoload_with=bind)
    users = sa.Table("users", sa.MetaData(), autoload_with=bind)
    unassigned_posts = bind.scalar(
        sa.select(sa.func.count())
        .select_from(posts)
        .where(posts.c.user_id.is_(None))
    )

    if unassigned_posts:
        admin_id = bind.scalar(
            sa.select(users.c.id)
            .where(users.c.role == 2, users.c.status == 1)
            .order_by(users.c.id)
            .limit(1)
        )
        if admin_id is None:
            raise RuntimeError(
                "Create an approved admin account before migrating existing posts"
            )
        bind.execute(
            posts.update()
            .where(posts.c.user_id.is_(None))
            .values(user_id=admin_id)
        )

    op.alter_column(
        "posts",
        "user_id",
        existing_type=sa.Integer(),
        nullable=False,
    )

    foreign_keys = sa.inspect(bind).get_foreign_keys("posts")
    if not any(
        foreign_key["constrained_columns"] == ["user_id"]
        and foreign_key["referred_table"] == "users"
        for foreign_key in foreign_keys
    ):
        op.create_foreign_key(
            "fk_posts_user_id_users",
            "posts",
            "users",
            ["user_id"],
            ["id"],
        )

    if not _has_index("posts", "ix_posts_user_id"):
        op.create_index("ix_posts_user_id", "posts", ["user_id"], unique=False)

    if "author_id" in post_columns:
        op.alter_column(
            "posts",
            "author_id",
            existing_type=sa.Integer(),
            nullable=True,
        )


def downgrade() -> None:
    foreign_keys = sa.inspect(op.get_bind()).get_foreign_keys("posts")
    for foreign_key in foreign_keys:
        if (
            foreign_key["constrained_columns"] == ["user_id"]
            and foreign_key["referred_table"] == "users"
            and foreign_key["name"] is not None
        ):
            op.drop_constraint(
                foreign_key["name"],
                "posts",
                type_="foreignkey",
            )

    if _has_index("posts", "ix_posts_user_id"):
        op.drop_index("ix_posts_user_id", table_name="posts")
    op.drop_column("posts", "user_id")
