---
name: performance-profiling
description: Find and fix performance bottlenecks by measuring first — profiling CPU/memory/IO, identifying the hot path, and proving the improvement with before/after numbers. Use when code is slow, resource-hungry, or before optimizing anything on a hunch.
---

# Performance Profiling

Optimization without measurement is superstition. Profile, fix the biggest
cost, re-measure — and stop when the numbers meet the requirement.

## When to use

- A page, job, query, or pipeline is slower than acceptable.
- Memory, CPU, or cloud cost is growing faster than usage.
- Before a rewrite justified by "performance".
- Not for: micro-optimizing code that is not on a hot path — readability
  wins there.

## Workflow

1. **Define the target in numbers.** "p95 latency < 300 ms at 50 rps" or
   "batch finishes in 10 min". Without a target you cannot know when to
   stop, and every optimization looks justified.
2. **Reproduce with realistic load and data.** Production-like volume,
   data distribution, and concurrency. Performance bugs hide at scale:
   the query that's fine on 100 rows is the outage on 10 million.
3. **Measure where time actually goes.** Use a profiler appropriate to the
   layer: sampling CPU profiler, memory profiler, query `EXPLAIN ANALYZE`,
   network waterfall, flame graph. Distinguish CPU time, IO wait, lock
   contention, and GC pauses — each has a different fix.
4. **Find the hot path, apply Amdahl.** Rank costs; the top item usually
   dominates. Speeding up 5% of runtime by 10× gains almost nothing.
   Fix the biggest cost first, then re-profile — the bottleneck moves.
5. **Check the usual suspects with evidence.** N+1 queries, missing
   indexes, unbounded result sets, repeated serialization, synchronous IO
   in a loop, accidental O(n²) (nested scans, `in list` inside a loop),
   chatty network calls that could batch, cache misses on hot keys.
6. **Change one thing, re-measure identically.** Same load, same data,
   same machine class. Record before/after with the method, not just the
   numbers. Beware caches warming between runs and noisy neighbors.
7. **Prefer algorithmic and IO wins over micro-tricks.** Better complexity,
   one query instead of a thousand, pagination/streaming instead of loading
   everything, caching with a correct invalidation story. Micro-optimizations
   last, only where the profiler still points.
8. **Guard the win.** Add a benchmark or performance test with a budget to
   CI for the hot path, and dashboards/alerts on the production metric you
   improved, so regressions are caught when they land.

## Checklist

- [ ] Numeric target defined (latency/throughput/cost, percentile, load)
- [ ] Reproduced at realistic data volume and concurrency
- [ ] Profiled: CPU vs IO vs locks vs GC distinguished
- [ ] Biggest cost identified; fixes ordered by impact
- [ ] N+1, indexes, O(n²), unbounded loads, chatty IO checked
- [ ] One change at a time; identical before/after measurement
- [ ] Algorithmic/IO fixes before micro-optimizations
- [ ] Benchmark/budget or production alert guards the improvement

## Anti-patterns

- **Optimizing by intuition** — the "obviously slow" function is often 2%
  of runtime; the profiler knows, you don't.
- **Benchmarking the wrong thing** — micro-benchmarks of a helper while
  the real cost is a database round trip per row.
- **Caching as a first resort** — a cache over an N+1 query adds
  invalidation bugs and still misses cold.
- **Premature parallelism** — threads/processes over an algorithmic problem
  buy complexity and contention, not speed.
- **Declaring victory on one run** — variance, warm caches, and empty
  dev databases lie. Repeat and use percentiles, not averages alone.

## Verification

- Before/after numbers from the same harness, load, and data, reported
  with percentiles (p50/p95/p99) where latency matters.
- Correctness suite green after the change — fast and wrong is wrong.
- Production metric watched after deploy to confirm the lab result holds
  under real traffic.
