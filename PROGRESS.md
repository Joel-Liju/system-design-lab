# Progress

## Now
- Project: 01-url-shortener
- Next session: 1.2 — ID generation (counter + base62 vs hashing vs random)
- Last session: 2026-12-21

## Projects
| # | Project | Status | Sessions done |
|---|---------|--------|---------------|
| 01 | URL shortener | In progress | 1 / 8 |
| 02 | Rate limiter | Not started | 0 |

## Session log (newest first)
### 2026-12-21 — 1.1 Requirements, estimates, API contract
- Built: FastAPI POST /shorten + GET /{code} on an in-memory dict; DESIGN.md with requirements, API contract and estimates (500M links/month)
- Quiz: 4/5 (missed: 301 vs 302, had it reversed; 301 is browser-cached)
- Tests: 8 pass · Load: n/a this session
- Trade-off review: regex URL validation is brittle (use a real URL parser); random vs counter IDs; in-memory STORE breaks across multiple workers (not yet understood)
- Weak spots: 301 vs 302 caching; shared state across worker processes
- Flashcards: Quizlet set "SDL 1.1 Requirements and estimates"
- Reading: DDIA 2nd ed. ch. 2 "Defining Nonfunctional Requirements" (load, percentiles, scalability)

## Weak spots to revisit
- 301 vs 302 caching behaviour (1.1)
- In-memory state vs multiple workers (1.1)

## Concepts learned
- Functional vs non-functional requirements, read/write ratio, capacity estimation (QPS, peak x3, storage), REST status codes for a shortener
