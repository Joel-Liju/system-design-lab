# URL Shortener: Design

## Functional requirements
- the user should be able send urls to server to be shortened. 
- the user should be able to use the url given by server to visit the longer version of url.

## Non-functional requirements
- The system must be highly available.
- The response time must be under 50millisecond, in an ideal scneario.

## API contract
- POST /shorten: status code -> 201 body -> {"url":long_url} returns {"code":str, "short_url":short_url}
                 status code -> 422 (invalid URL)
- GET /{code}: status code -> 302 body -> {"code": str}  return redirect with the long URL
               status code -> 404 (short code not found)
## Data model
- code -> long_url dictionary STORE.

## Estimates (500M new links/month, 100:1 reads, 5 years)
| Quantity | Your number | What it means for the design |
|----------|-------------|------------------------------|
| Writes/s | 500M / (30 x 100k s) = 500M / 3M s ≈ 170/s average, ≈ 500/s at peak (x3) | One Postgres handles thousands of simple inserts/s, so writes are not the bottleneck and need no sharding for throughput. |
| Reads/s  | 170 x 100 ≈ 17,000/s average, ≈ 50,000/s at peak (x3) | The real problem. One Postgres does roughly 10-20k indexed lookups/s, so we need a Redis cache (~100k/s) and several stateless app instances (sessions 1.6, 1.7). |
| Storage  | 500M x 12 x 5 yrs = 30B links; 30B x ~500 bytes ≈ 15 TB | Too big to be comfortable on one Postgres node: plan partitioning/sharding by code, large disks, and an expiry/retention policy. |

**Code space check:** 62^8 ≈ 2.18e14 possible 8-char codes; 30B links use about 0.014% of it, so a random code collides on roughly 1 insert in 7,000. The retry loop almost never runs, but a check-then-write is still unsafe once several servers share a database (a UNIQUE constraint solves it, session 1.3).

**Why peak x3:** capacity is sized for the busiest moments, not the average, or the system falls over at peak.

## Code generation strategy
The strategy that I choose is the counter increment, and then encode it into base62. 
As this ensures that, I don't have to constantly check for collisions, instead, I can just store this in a shared location with a lock, and ensure that, when people access it, they can use the lock to use it.

## Open questions
- What is the percentile for 50 ms
- what database to use