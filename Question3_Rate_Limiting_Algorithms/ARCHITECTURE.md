# Architecture — Rate Limiting (Question 3)

This document describes the component architecture, data flows, and production hardening suggestions for the Token Bucket and Leaky Bucket implementations.

## Components

- rate_limiters (in `rate_limiters.py`)
  - TokenBucket: in-memory token counter, refill on-demand.
  - LeakyBucket: in-memory queue level, leak (process) on-demand.
  - RateLimiter: composition of TokenBucket + LeakyBucket for combined policies.

- demo & tests
  - `demo.py`: single-process scripted and interactive demos.
  - `test_rate_limiters.py`: unit tests, concurrency tests, and benchmarks.

- Flask API demo
  - `flask_demo_api.py`: example endpoints using decorators to enforce limits and return 429 with JSON + headers.

## Data flow (simple request)
1. Incoming request arrives at API gateway / Flask endpoint.
2. Decorator checks TokenBucket.consume(): if False → return 429 (Retry-After computed by wait_for_tokens()).
3. If token consumed, LeakyBucket.add_request() checks capacity: if False → return 429 and (optionally) return token.
4. If both pass, request is processed; metrics are emitted and headers show remaining allowance.

## Production hardening

1. Time source
   - Replace `time.time()` with `time.monotonic()` to avoid clock jumps.

2. Concurrency and distribution
   - In production, run multiple API workers and use shared state (Redis). Example approaches:
     - Token Bucket via Redis: use INCRBY + EXPIRE or Lua scripts to atomically add tokens and consume.
     - Leaky Bucket via Redis sorted sets or rolling window counters.

3. Atomicity & correctness
   - Use atomic Lua scripts when interacting with Redis to avoid races (compute refill, cap, consume in one script).

4. Observability
   - Emit metrics to Prometheus: allowed, denied, current_tokens, queue_length, retry_after distribution.
   - Tag metrics by endpoint and user tier.

5. Backpressure & graceful degradation
   - Prefer returning 429 with a clear Retry-After header.
   - For heavy load, prefer shedding non-critical work and prioritizing premium traffic.

6. Configuration & feature flags
   - Externalize limits into config (YAML/ENV) per endpoint and per user tier.

## Example production migration steps
1. Implement a Redis-backed TokenBucket API that mirrors `consume()` semantics.
2. Replace in-memory per-user limiters in `flask_demo_api.py` with Redis-backed factory.
3. Add Prometheus exporter and instrument all limiter operations.
4. Load test with Gatling/Locust and tune capacity/refill based on real traffic patterns.

## Diagram (ASCII)

 API Client
    |
    v
  Load Balancer
    |
    v
  API Server(s) -- decorator checks --> Redis (shared limiter state)
    |                                   ^
    v                                   |
  Business logic                       Metrics/Monitoring

---
This architecture document is compact; expand into sequence diagrams or Redis Lua examples as a follow-up if needed.
