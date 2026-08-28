## Architecture Decision Record (ADR)

`docs/adr/001-vector-db-choice.md`.

* **Context:** Need high-performance, local execution for vector lookups within a strict 15-minute build and <15s runtime latency.
* **Options:** FAISS (In-Memory Flat/HNSW) vs. ChromaDB (Persistent).
* **Decision:** FAISS (`IndexFlatIP`) because the total corpus footprint (~500 pages) completely fits in RAM, requires zero external server setup, and achieves optimal vector retrieval speed via normalized dot product comparisons.