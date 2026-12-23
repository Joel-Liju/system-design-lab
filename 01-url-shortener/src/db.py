import os

from psycopg_pool import ConnectionPool

DEFAULT_DSN = "postgresql://sdl:sdl@localhost:5432/shortener"


def get_dsn() -> str:
    """DATABASE_URL from the environment, else DEFAULT_DSN."""
    return os.environ.get("DATABASE_URL", DEFAULT_DSN)


def make_pool(min_size: int = 2, max_size: int = 10) -> ConnectionPool:
    """Open and return a connection pool for get_dsn().
    Contract: the pool is open and has waited for min_size connections."""
    return ConnectionPool(get_dsn(), min_size=min_size, max_size=max_size)
