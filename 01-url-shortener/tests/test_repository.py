from concurrent.futures import ThreadPoolExecutor

import psycopg
import pytest
from psycopg_pool import ConnectionPool

from src.repository import LinkRepository
from tests.conftest import DSN, apply_migrations


def test_create_returns_increasing_positive_ids(clean_db):
    repo = LinkRepository(clean_db)
    a = repo.create("https://example.com/a")
    b = repo.create("https://example.com/b")
    assert isinstance(a, int) and a >= 1
    assert b > a


def test_get_returns_url(clean_db):
    repo = LinkRepository(clean_db)
    i = repo.create("https://example.com/a")
    assert repo.get(i) == "https://example.com/a"


@pytest.mark.parametrize("bad_id", [999_999, 0, -5, 2**63, 2**80])
def test_get_unknown_or_out_of_range_is_none(clean_db, bad_id):
    assert LinkRepository(clean_db).get(bad_id) is None


def test_long_url_rejects_null(clean_db):
    with pytest.raises(psycopg.errors.NotNullViolation):
        with clean_db.connection() as conn:
            conn.execute("INSERT INTO links (long_url) VALUES (NULL)")


def test_created_at_is_filled_by_default(clean_db):
    LinkRepository(clean_db).create("https://example.com/a")
    with clean_db.connection() as conn:
        (created_at,) = conn.execute("SELECT created_at FROM links").fetchone()
    assert created_at is not None


def test_migration_is_idempotent(pool):
    apply_migrations(pool)
    apply_migrations(pool)


def test_concurrent_creates_get_unique_ids(clean_db):
    repo = LinkRepository(clean_db)

    def work(_):
        return [repo.create("https://example.com/x") for _ in range(50)]

    with ThreadPoolExecutor(max_workers=20) as ex:
        ids = [i for batch in ex.map(work, range(20)) for i in batch]
    assert len(ids) == 1000
    assert len(set(ids)) == 1000


def test_small_pool_does_not_deadlock_under_load(clean_db):
    small = ConnectionPool(DSN, min_size=1, max_size=2, open=True)
    small.wait()
    try:
        repo = LinkRepository(small)
        with ThreadPoolExecutor(max_workers=16) as ex:
            ids = list(ex.map(lambda _: repo.create("https://example.com/y"), range(200)))
        assert len(set(ids)) == 200
    finally:
        small.close()
