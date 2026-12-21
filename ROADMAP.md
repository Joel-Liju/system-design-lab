# System Design Lab: Roadmap

## Roadmap (project-led, each harder than the last)

| # | System | Language | Concepts | Tools introduced | Done when |
|---|--------|----------|----------|------------------|-----------|
| 01 | URL shortener | Python (FastAPI) | REST APIs, ID generation, SQL indexing, cache-aside, read-heavy scaling, estimates | Postgres, Redis, Docker Compose, k6 | 1,000 redirects/s, p99 < 50 ms |
| 02 | Rate limiter | C# (.NET) | Token bucket, sliding window, atomic ops, distributed counters, API gateways | Redis + Lua, Prometheus, Grafana (monitoring lesson) | 2,000 req/s, < 2 ms added p99, limits accurate within 1% |
| 03 | Notification service | Python | Async processing, queues vs logs, retries, backoff, idempotency, dead-letter queues | RabbitMQ, then Kafka | 10,000 msgs/min, zero lost messages when a worker is killed |
| 04 | Chat app | C# (.NET) | WebSockets, presence, fan-out, ordering, scaling stateful servers | WebSockets, Redis pub/sub, Nginx (failure testing starts) | 5,000 concurrent connections, delivery p99 < 200 ms, survives a server restart |
| 05 | News feed | C# (.NET) | Fan-out on write vs read, celebrity problem, sharding, cursor pagination, replicas | Postgres partitioning + read replicas | Feed read p99 < 100 ms, 100k users, one 50k-follower account |
| 06 | Typeahead / search | Python | Tries, inverted indexes, ranking, precomputation, edge caching | OpenSearch | Suggestions p99 < 50 ms over 1M terms |
| 07 | Web crawler | Python (asyncio) | URL frontier, politeness, Bloom-filter dedup, distributed workers, backpressure | Kubernetes locally (kind), Redis | 50 pages/s, no duplicate fetches, per-host limits respected |
| 08 | Analytics pipeline | Python | Stream vs batch, event vs processing time, columnar storage, exactly-once trade-offs | Kafka, ClickHouse, cloud free tier | 5,000 events/s ingest, dashboard queries < 1 s, deployed to cloud |

Every project is also done only when all tests pass and SUMMARY.md is written.
Projects added later with "plan a project: X" slot into this table.

## Project 01 sessions (URL shortener)

| Session | Concept | Build | Checked by |
|---------|---------|-------|------------|
| 1.1 | Requirements, read/write ratio, estimates, API contracts | DESIGN.md; FastAPI POST /shorten + GET /{code} on an in-memory dict | Quiz; API tests; estimates reviewed |
| 1.2 | ID generation: counter + base62 vs hashing vs random, collisions | Base62 encoder + chosen ID strategy | Quiz; round-trip and 1M no-collision tests |
| 1.3 | Relational storage: schema, keys, indexes, connection pooling | Postgres in Compose; repository layer; migrations | Quiz; integration tests on real Postgres |
| 1.4 | Redirects: 301 vs 302, click analytics, idempotent writes | Redirect endpoint, duplicate-URL handling, click counter | Quiz; status-code tests |
| 1.5 | Measuring: throughput, latency percentiles, bottlenecks | First k6 test; baseline recorded in DESIGN.md | Quiz; explain where the time goes |
| 1.6 | Caching: cache-aside, TTLs, eviction, hit rate, stampedes | Redis on the read path | Quiz; load-test gain; hit rate measured |
| 1.7 | Scaling out: stateless services, load balancing, DB connection limits | 3 instances behind Nginx | Quiz; 1,000 redirects/s, p99 < 50 ms |
| 1.8 | Expiry and custom aliases: TTL cleanup, background jobs, uniqueness | Expiring links, custom aliases; SUMMARY.md | Project quiz; tests pass; summary reviewed |

## Reading per project

- Book: Designing Data-Intensive Applications, matched by topic (storage and indexing for 01, replication and partitioning for 05–06, stream processing for 03 and 08).
- Blogs: a write-up from a company that built the same thing (e.g. Stripe on rate limiting, Discord on message storage, Twitter/X on timelines).
- Official docs for every tool used.
