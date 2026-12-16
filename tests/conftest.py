import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import make_url


from app.core.config import settings
from app.core.database import Base
from app.core.dependencies import get_db
from app.core.seed import seed_database
from app.main import app


TEST_DB = "devblog_test"

database_url = make_url(settings.DATABASE_URL)
ADMIN_DATABASE_URL = database_url.set(database="postgres")
TEST_DATABASE_URL = database_url.set(database=TEST_DB)


@pytest.fixture(scope="session")
def test_engine():
    """Create a temporary Postgres database once for the whole test run."""
    admin_engine = create_engine(
        ADMIN_DATABASE_URL,
        isolation_level="AUTOCOMMIT",
    )

    with admin_engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)"))
        conn.execute(text(f"CREATE DATABASE {TEST_DB}"))

    engine = create_engine(TEST_DATABASE_URL)
    Base.metadata.create_all(engine)

    yield engine

    engine.dispose()
    with admin_engine.connect() as conn:
        conn.execute(text(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)"))
    admin_engine.dispose()


@pytest.fixture
def seed(test_engine):
    """Reset all tables and load the JSON seed data before every test."""
    with test_engine.begin() as conn:
        conn.execute(
            text(
                "TRUNCATE TABLE posts, categories, authors "
                "RESTART IDENTITY CASCADE"
            )
        )

    Session = sessionmaker(bind=test_engine)
    with Session.begin() as session:
        seed_database(session)


@pytest.fixture
def client(test_engine, seed):
    """Provide a FastAPI TestClient wired to the temporary test database."""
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
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
