# Implementation Guide — Question 3

This document explains how to run, test, and tune the Token Bucket and Leaky Bucket implementations in this folder.

## Quick start (commands)
All commands assume you are in the repo root or specify the full path.

PowerShell / Windows examples:

```powershell
# (optional) create and activate virtualenv
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r "E:\API Assignment\Question3_Rate_Limiting_Algorithms\requirements.txt"

# Run demonstrations (interactive):
python "E:\API Assignment\Question3_Rate_Limiting_Algorithms\demo.py"

# Run demo non-interactively (auto 'n' to skip interactive):
echo n | python "E:\API Assignment\Question3_Rate_Limiting_Algorithms\demo.py"

# Run unit & performance tests:
python "E:\API Assignment\Question3_Rate_Limiting_Algorithms\test_rate_limiters.py"

# Start Flask demo API (listens on port 5001):
python "E:\API Assignment\Question3_Rate_Limiting_Algorithms\flask_demo_api.py"
```

## Code pointers
- `rate_limiters.py`
  - `TokenBucket` — methods: `consume(tokens=1)`, `peek()`, `wait_for_tokens(tokens=1)`, `get_stats()`.
  - `LeakyBucket` — methods: `add_request(requests=1)`, `peek()`, `time_until_space(requests=1)`, `get_stats()`.
  - `RateLimiter` — `allow_request()` combines both; `get_combined_stats()` returns nested stats.

- `flask_demo_api.py`
  - Shows how to attach decorators to endpoints and includes status endpoints `/status` and `/stats`.

## How to tune parameters
- capacity: maximum burst or buffer size. Increase to allow larger bursts (TokenBucket) or larger queue (LeakyBucket).
- refill_rate / leak_rate: tokens/requests per second. Increase to raise sustained throughput.

Example: 100 requests/minute → refill_rate = 100 / 60 ≈ 1.667 tokens/sec; capacity = 100 to allow a minute-long burst.

## Production considerations (quick checklist)
- Use `time.monotonic()` instead of `time.time()` to avoid system clock adjustments.
- For distributed systems, move limiter state to Redis (INCR/EXPIRE or Lua scripts) or a central token service.
- Use consistent keying for per-user limits (API keys, user-id, IP) and store limiters in a shared cache.
- Emit metrics: counters for allowed/denied, average queue length, consumed tokens, and latency.
- Expose `Retry-After` / `X-RateLimit-*` headers (the Flask demo shows example headers).

## Extending the code
- Add per-endpoint configuration by mapping endpoint names to limiter instances.
- Replace in-memory storage with a small wrapper class that uses Redis; keep the same `consume`/`add_request` interface.

## Troubleshooting
- If tests are flaky due to timing, increase sleep buffers in tests (we used 0.1–1s buffers where necessary).
- If you see negative levels — bug in leak/refill code; inspect `_leak()` and `_refill()`.

---
This file is intended to be included in the assignment as the implementation guide and run-commands.
