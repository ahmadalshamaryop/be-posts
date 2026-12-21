import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, delete
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import security
from app.core.database import Base
from app.core.dependencies import get_db
from app.core.enums import Role, UserStatus
from app.core.rate_limiter import rate_limit_router
from app.core.security import create_access_token
from app.core.seed import seed_database
from app.main import app
from app.model.categoriesModel import Categories
from app.model.postsModel import Posts
from app.model.usersModel import Users


@pytest.fixture(scope="session")
def test_engine():
    """Create an isolated in-memory database for the test run."""
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def seed(test_engine, monkeypatch):
    """Reset the test schema and load the post/category seed data."""
    monkeypatch.setattr(
        security,
        "SECRET_KEY",
        "test-secret-key-with-at-least-32-bytes",
    )
    Session = sessionmaker(bind=test_engine, expire_on_commit=False)
    with Session() as session:
        session.execute(delete(Posts))
        session.execute(delete(Categories))
        session.execute(delete(Users))
        session.commit()

        admin = Users(
            name="Test Admin",
            username="test-admin",
            password="not-used-by-tests",
            role=Role.ADMIN,
            status=UserStatus.APPROVED,
        )
        regular_user = Users(
            name="Test User",
            username="test-user",
            password="not-used-by-tests",
            role=Role.USER,
            status=UserStatus.APPROVED,
        )
        session.add_all([admin, regular_user])
        session.commit()
        seed_database(session)
        return {
            "admin": admin,
            "user": regular_user,
            "admin_headers": {
                "Authorization": f"Bearer {create_access_token(admin.id)}"
            },
            "user_headers": {
                "Authorization": f"Bearer {create_access_token(regular_user.id)}"
            },
        }


@pytest.fixture
def client(test_engine, seed):
    """Provide a TestClient wired to the isolated test database."""
    TestSession = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[rate_limit_router] = lambda: None
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
