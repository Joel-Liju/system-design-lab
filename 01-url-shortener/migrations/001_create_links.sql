-- TODO: create the `links` table. Contract (tests check these):
--   * table name: links
--   * id          BIGSERIAL PRIMARY KEY
--   * long_url    TEXT, must not accept NULL
--   * created_at  TIMESTAMPTZ, must not accept NULL, defaults to now()
--   * running this file twice must NOT fail (idempotent)
CREATE TABLE if NOT EXISTS links (
    id BIGSERIAL PRIMARY KEY, 
    long_url TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
)