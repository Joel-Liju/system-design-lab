import os
import pathlib

import psycopg
import pytest
from psycopg import sql
from psycopg_pool import ConnectionPool

# Tests use their OWN database so TRUNCATE can never touch your real data.
# Set before src.app is imported, so the app's get_dsn() sees it too.
ADMIN_DSN = os.getenv("ADMIN_DATABASE_URL", "postgresql://sdl:sdl@localhost:5432/postgres")
TEST_DB = "shortener_test"
DSN = os.getenv("TEST_DATABASE_URL", f"postgresql://sdl:sdl@localhost:5432/{TEST_DB}")
os.environ["DATABASE_URL"] = DSN

MIGRATIONS = pathlib.Path(__file__).resolve().parent.parent / "migrations"


def ensure_test_db() -> None:
    with psycopg.connect(ADMIN_DSN, autocommit=True) as conn:
        exists = conn.execute("SELECT 1 FROM pg_database WHERE datname = %s", (TEST_DB,)).fetchone()
        if not exists:
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(TEST_DB)))


def apply_migrations(pool: ConnectionPool) -> None:
    for sql_file in sorted(MIGRATIONS.glob("*.sql")):
        with pool.connection() as conn:
            conn.execute(sql_file.read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def pool():
    ensure_test_db()
    p = ConnectionPool(DSN, min_size=2, max_size=10, open=True)
    p.wait()
    apply_migrations(p)
    yield p
    p.close()


@pytest.fixture
def clean_db(pool):
    with pool.connection() as conn:
        conn.execute("TRUNCATE links RESTART IDENTITY")
    return pool
