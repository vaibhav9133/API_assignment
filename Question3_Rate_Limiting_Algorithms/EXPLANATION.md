# Question 3 — Rate Limiting Algorithms (Token Bucket & Leaky Bucket)

This document explains the implemented algorithms, their purpose, key properties, and the contract for the code in this folder.

## Summary
- Implementations: `TokenBucket`, `LeakyBucket`, and a combined `RateLimiter` (wrapper).
- Usage: in-memory, thread-safe Python limiters suitable for single-process demos and unit tests.

## Contract (inputs / outputs / error modes)
- TokenBucket(capacity: int, refill_rate: float, initial_tokens: Optional[int])
  - Inputs: capacity (max tokens), refill_rate (tokens/sec), optional initial tokens
  - Behavior: `consume(n=1)` returns True if tokens available and consumes them; False otherwise.
  - Observability: `peek()`, `get_stats()`, `wait_for_tokens(n)`.

- LeakyBucket(capacity: int, leak_rate: float)
  - Inputs: capacity (max queued requests), leak_rate (requests/sec processed)
  - Behavior: `add_request(n=1)` enqueues requests if space available; returns False when full.
  - Observability: `peek()`, `get_stats()`, `time_until_space(n)`.

- Combined RateLimiter
  - Uses both algorithms: request must pass token bucket and be accepted into leaky bucket.

## Key properties
- Thread-safe: locks used around state updates (suitable for concurrent tests/demos).
- Time-based updates: refilling/leaking is calculated on demand based on elapsed time.
- In-memory only: for distributed/production use a shared store (Redis) or central token service.

## Edge cases & assumptions
- Time source: current implementation uses `time.time()`; for monotonic safety prefer `time.monotonic()` in production.
- Floating-point timing noise: counters are rounded to 2 decimals to avoid tiny drift and flaky tests.
- Persistence: limiters are ephemeral in memory. Restart resets state.
- Precision: rounding is coarse (0.01 units) — good enough for API demos and tests; adjust as needed.

## When to choose which
- Token Bucket: when you want to allow bursts up to capacity and control average rate.
- Leaky Bucket: when you want a steady output rate (traffic smoothing) and bounded queue.
- Combined: when you need both immediate rate control and smoothing of accepted requests.

## Files of interest
- `rate_limiters.py` — core algorithm implementations.
- `demo.py` — scripted and interactive demonstrations.
- `test_rate_limiters.py` — unit, concurrency, and performance tests.
- `flask_demo_api.py` — example API using the limiters and illustrating headers/429 responses.

## Quick README pointer
Run `python demo.py` to see the demonstrations. For automated validation run `python test_rate_limiters.py`.

---
Generated for the assignment: compact explanation suitable for report inclusion.
