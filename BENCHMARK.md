# 📊 Cache Benchmark Results

## Overview

The in-memory **TTL cache** was evaluated using **52 requests** sent to the `/ask` endpoint.

**Benchmark dataset:**

- **25 unique questions**
- **27 repeated questions**

The benchmark was executed twice:

1. **Baseline:** Cache disabled (`TTL = 0`)
2. **Optimized:** Cache enabled (`TTL = 300s`)

This setup simulates a realistic production workload where repeated user queries are common.

---

# 📈 Benchmark Summary

| Metric | Without Cache | With Cache | Improvement |
|---------|--------------:|-----------:|------------:|
| Total Requests | 52 | 52 | — |
| p50 Latency | **1488.17 ms** | **1462.77 ms** | ~1.02× |
| p95 Latency | **2009.17 ms** | **1745.35 ms** | **1.15× faster** |
| Cache Hit Rate | 0.00% | **32.69%** | +32.69 pp |
| Cache Hits | 0 | 17 | — |
| Cache Misses | 52 | 35 | — |

---

# ⚡ Cache Performance

With caching enabled:

- **17 requests** were served directly from memory.
- **35 requests** required retrieval and LLM generation.

| Request Type | Count | Average Latency |
|--------------|------:|----------------:|
| Cache Hit | 17 | **~21 ms** |
| Cache Miss | 35 | **~1480 ms** |

## Key Result

Cached requests are approximately **70× faster** than full retrieval + LLM execution.

```text
Average Cache Hit   ≈   21 ms
Average Cache Miss  ≈ 1480 ms

Speedup ≈ 70×
```

---

# 📉 Latency Distribution

```text
Latency (ms)

0–50        █████████████████ (17 cache hits)

1000–1500   ██████████████████████████████ (30 misses)

1500–2000   █████ (5 misses)
```

The benchmark shows a clear **bimodal latency distribution**:

- **15–40 ms** for cached responses
- **1400–2000 ms** for LLM-generated responses

---

# 📊 Percentile Analysis

Although the **p50 latency** changed only slightly, the **p95 latency improved by approximately 15%**.

This happens because:

- Most requests (**67%**) were still cache misses, keeping the median relatively unchanged.
- Cached responses significantly reduced the slowest requests, improving tail latency.

---

# 💰 LLM Cost Savings

Each cache hit avoids an expensive LLM API call.

During the benchmark:

- **17 out of 52** requests were served from cache.
- **32.69%** of potential LLM requests were eliminated.

In production workloads with higher query repetition (50–70% cache hit rate), token usage and API costs can be reduced by **half or more**.

---

# ✅ Conclusions

- **32.69% cache hit rate** achieved during testing.
- Cached responses completed in **~21 ms**, compared to **~1480 ms** for cache misses.
- Cached requests were approximately **70× faster**.
- **p95 latency improved by 15%**, reducing worst-case response times.
- **32.69% fewer LLM API calls**, lowering operational costs.

Overall, the TTL cache successfully transforms expensive retrieval and generation requests into near-instant memory lookups, making it an effective optimization for production RAG systems handling repeated user queries.