from psycopg_pool import ConnectionPool


class LinkRepository:
    """All SQL lives here. Routes never see SQL."""

    def __init__(self, pool: ConnectionPool) -> None:
        self.pool = pool

    def create(self, long_url: str) -> int:
        """Insert a link and return its new id (a positive int).
        Contract: one round trip to the database; ids are unique and increasing
        even when called from many threads at once.
        Use parameterized queries, never string formatting."""
        with self.pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO links (long_url) VALUES (%s) RETURNING id",
                    (long_url,),
                )
                link_id = cur.fetchone()[0]
        return link_id

    def get(self, link_id: int) -> str | None:
        """Return the long_url for link_id, or None if it doesn't exist.
        Contract: also returns None (not an exception) for ids that do not
        fit in a BIGINT (> 2**63 - 1) or are < 1."""
        if link_id < 1 or link_id > 2**63 - 1:
            return None
        with self.pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT long_url FROM links WHERE id = %s",
                    (link_id,),
                )
                row = cur.fetchone()
        return row[0] if row else None