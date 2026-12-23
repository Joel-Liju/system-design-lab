# Progress

## Now
- Project: 01-url-shortener
- Next session: 1.4 — Redirects: 301 vs 302, click analytics, idempotent writes
- Last session: 2026-12-22 (1.3)

## Projects
| # | Project | Status | Sessions done |
|---|---------|--------|---------------|
| 01 | URL shortener | In progress | 3 / 8 |
| 02 | Rate limiter | Not started | 0 |

## Session log (newest first)
### 2026-12-22 — 1.3 Persistence with Postgres
- Built: Postgres 16 in Compose, links table migration, connection pool (lifespan + app.state), LinkRepository, app moved off in-memory STORE; tests use a separate shortener_test DB
- Quiz: 5/5
- Tests: 33 pass · Measured (1M rows): PK index scan well under 1 ms vs parallel seq scan 34.8 ms execution (read Execution Time, not Planning Time)
- Trade-offs: removed hand-written URL regex (rejected valid URLs with - ~ +; use AnyHttpUrl); code derived from id (no custom aliases, multi-DB sequences collide); pool max 10 per process is generous for ~1 ms queries; tests must not share the dev database
- Weak spots: Python scoping (assigning a name in a function makes it local); extrapolating one timing linearly instead of measuring
- Flashcards: Quizlet set "SDL 1.3 Postgres persistence"
- Reading: PostgreSQL docs, "Using EXPLAIN" (performance tips chapter)

### 2026-12-21 — 1.2 ID generation
- Built: base62 encode/decode (src/ids.py) and CodeGenerator (counter + base62); DESIGN.md strategy paragraph
- Quiz: 3/5, then re-explained + follow-up (missed: base62 digit order, birthday paradox sqrt(N)); follow-up B correct
- Tests: 18 pass (incl. 1M no-collision) · Load: n/a this session
- Trade-offs: counter is guessable/enumerable and its in-process state breaks with multiple workers (use Redis INCR, DB sequence, or ID blocks); s[1:] in decode is quadratic (fine for 8 chars)
- Weak spots: birthday-paradox math; spotting hidden O(n^2) in loops
- Flashcards: Quizlet set "SDL 1.2 ID generation"
- Reading: Instagram Engineering, "Sharding & IDs at Instagram"

### 2026-12-21 — 1.1 Requirements, estimates, API contract
- Built: FastAPI POST /shorten + GET /{code} on an in-memory dict; DESIGN.md with requirements, API contract and estimates (500M links/month)
- Quiz: 4/5 (missed: 301 vs 302, had it reversed; 301 is browser-cached)
- Tests: 8 pass · Load: n/a this session
- Trade-off review: regex URL validation is brittle (use a real URL parser); random vs counter IDs; in-memory STORE breaks across multiple workers (not yet understood)
- Weak spots: 301 vs 302 caching; shared state across worker processes
- Flashcards: Quizlet set "SDL 1.1 Requirements and estimates"
- Reading: DDIA 2nd ed. ch. 2 "Defining Nonfunctional Requirements" (load, percentiles, scalability)

## Weak spots to revisit
- Python name scoping inside functions (1.3)
- Measure, don't extrapolate timings (1.3)
- Birthday-paradox math (1.2)
- Hidden O(n^2) in loops (1.2)
- 301 vs 302 caching behaviour (1.1)
- In-memory state vs multiple workers (1.1)

## Concepts learned
- Functional vs non-functional requirements, read/write ratio, capacity estimation (QPS, peak x3, storage), REST status codes for a shortener, base62 encoding, counter vs random vs hash IDs, Postgres schema and B-tree indexes, EXPLAIN ANALYZE, connection pooling, FastAPI lifespan
