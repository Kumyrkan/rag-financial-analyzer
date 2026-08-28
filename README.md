# 📊 Financial RAG System

Retrieval-Augmented Generation (RAG) система для анализа финансовых отчетов **10-K** компаний **Apple, Microsoft, Amazon, NVIDIA и Tesla**.

Проект использует **FAISS** для семантического поиска, **Sentence Transformers** для построения эмбеддингов и **OpenRouter LLM** для генерации ответов с обязательным указанием источников.

---

# 🚀 Installation & Setup

## Requirements

Перед началом убедитесь, что установлено следующее:

| Requirement | Version |
|-------------|---------|
| Python | **3.10+** (рекомендуется **3.12**) |
| Operating System | macOS / Linux / Windows |
| RAM | минимум **4 GB** |
| Disk Space | около **500 MB** |

---

# 🔧 Quick Installation

Полная установка проекта занимает около **5 минут**.

## 1. Clone Repository

```bash
git clone <repository-url>
cd production_RAG
```

---

## 2. Create Virtual Environment

### Python 3.12

```bash
python3.12 -m venv venv
```

### Activate Environment

macOS / Linux

```bash
source venv/bin/activate
```

Windows

```powershell
venv\Scripts\activate
```

---

## 3. Install Dependencies

Используя Makefile:

```bash
make install
```

или вручную

```bash
pip install -r requirements.txt
```

---

## Installed Packages

| Package | Purpose |
|----------|----------|
| FastAPI | REST API |
| Uvicorn | ASGI Server |
| FAISS | Vector Database |
| Sentence Transformers | Text Embeddings |
| OpenAI SDK | OpenRouter Client |
| python-dotenv | Environment Variables |
| cachetools | TTL Cache |
| tenacity | Retry Logic |
| python-json-logger | Structured Logging |
| pytest | Testing |
| httpx | API Testing |

---

# ⚙️ Environment Configuration

## Create `.env`

```bash
cp .env.example .env
```

---

## Configure Environment Variables

```env
############################################
# OpenRouter
############################################

OPENROUTER_API_KEY=sk-or-v1-your-key
OPENROUTER_MODEL=meta-llama/llama-3.2-3b-instruct:free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

############################################
# Logging
############################################

LOG_LEVEL=INFO

############################################
# Cache
############################################

CACHE_TTL_SECONDS=300
CACHE_MAX_SIZE=1024

############################################
# Retry
############################################

MAX_RETRIES=3
RETRY_MIN_WAIT=2
RETRY_MAX_WAIT=10

############################################
# Paths
############################################

DATA_DIR=./data
INDEX_DIR=./index
```

---

## Getting an OpenRouter API Key

1. Go to

```
https://openrouter.ai/keys
```

2. Sign in (GitHub login is supported)

3. Click **Create Key**

4. Copy the generated key into your `.env`

---

# 📚 Building the FAISS Index

The index only needs to be built **once**.

Using Makefile:

```bash
make index
```

or manually:

```bash
python3 scripts/build_index.py
```

---

## What Happens During Indexing?

The pipeline performs the following steps:

1. Loads PDF financial reports from the `data/` directory.
2. Extracts raw text.
3. Splits text into semantic chunks.
4. Generates embeddings.
5. Builds the FAISS vector index.
6. Stores metadata for retrieval.

---

## Chunking Strategy

| Parameter | Value |
|-----------|------|
| Chunk Size | 500 tokens |
| Chunk Overlap | 50 tokens |
| Metadata | file, page, section |

---

## Generated Files

```
index/
├── faiss_index.bin
├── metadata.json
└── embedding_cache.pkl
```

---

## Expected Build Time

Approximately **2–5 minutes**, depending on CPU performance.

---

# 🌐 Running the API Server

## Using Makefile

```bash
make serve
```

---

## Running Manually

```bash
uvicorn app.main:app \
    --reload \
    --host 0.0.0.0 \
    --port 8000
```

---

## Server URLs

Application

```
http://localhost:8000
```

Swagger UI

```
http://localhost:8000/docs
```

ReDoc Documentation

```
http://localhost:8000/redoc
```

---

# 📌 Available Endpoints

| Endpoint | Description |
|-----------|-------------|
| `POST /ask` | Ask a question about the financial reports |
| `GET /health` | Health check |
| `GET /ready` | Index readiness |
| `GET /metrics` | Runtime metrics |

---

# ✅ Next Step

После запуска сервера можно:

- выполнить полный набор тестов;
- проверить работу API;
- запустить smoke test;
- измерить производительность кэша с помощью benchmark.

---

# 🧪 Testing

Перед использованием рекомендуется убедиться, что все тесты проходят успешно.

## Run All Tests

Используя Makefile:

```bash
make test
```

или напрямую:

```bash
python3 -m pytest tests/ -v
```

---

## Expected Output

```text
tests/test_api.py::test_health_endpoint PASSED
tests/test_api.py::test_ask_endpoint PASSED
tests/test_prompt.py::test_all_companies_presence PASSED
tests/test_reliability.py::test_retry_mechanism PASSED
tests/test_retrieval.py::test_retrieval_meets_threshold PASSED

========================
12 passed in 45.23s
========================
```

---

## Run Individual Test Suites

### API Tests

```bash
python3 -m pytest tests/test_api.py -v
```

### Reliability Tests

```bash
python3 -m pytest tests/test_reliability.py -v
```

### Retrieval Tests

```bash
python3 -m pytest tests/test_retrieval.py -v
```

### Prompt Regression Tests

```bash
python3 -m pytest tests/test_prompt.py -v
```

### Verbose Output

```bash
python3 -m pytest tests/ -v -s
```

---

# 🔍 Smoke Test

После свежего клонирования проекта рекомендуется выполнить полный smoke test.

```bash
make smoke-test
```

---

## What Does Smoke Test Verify?

The script automatically performs the following checks:

- ✅ Python version (3.10+)
- ✅ Dependency installation
- ✅ `.env` configuration
- ✅ Test execution
- ✅ FastAPI startup
- ✅ `/health` endpoint
- ✅ Server shutdown
- ✅ Final project validation

---

## Expected Output

```text
✅ Python version: 3.12.13
✅ Dependencies installed
✅ .env file exists
✅ All tests passed
✅ Server started successfully
✅ Health check OK
✅ Smoke Test PASSED
```

---

# 📡 API Usage

---

## Health Check

```bash
curl http://localhost:8000/health
```

Response

```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

## Readiness Check

```bash
curl http://localhost:8000/ready
```

Response

```json
{
  "ready": true,
  "index_loaded": true,
  "chunks_count": 1234
}
```

---

## Ask a Question

```bash
curl -X POST http://localhost:8000/ask \
-H "Content-Type: application/json" \
-H "x-request-id: demo-request-123" \
-d '{
    "question":"What was Apple'\''s revenue in 2025?",
    "top_k":5
}'
```

---

## Response Example

```json
{
  "answer": "Apple's total revenue in fiscal year 2025 was $391.035 billion.",
  "sources": [
    {
      "file": "AAPL_10K_2025.pdf",
      "page": 23,
      "section": "10-K Financial Report"
    }
  ],
  "confidence": 0.95,
  "used_context": true
}
```

---

## Request Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| question | string | User question |
| top_k | integer | Number of retrieved chunks |

Default value:

```
top_k = 5
```

---

## Optional Headers

| Header | Description |
|----------|-------------|
| x-request-id | Custom request identifier for tracing |

If omitted, the server automatically generates a UUID.

---

# 📊 Metrics Endpoint

Retrieve current runtime metrics:

```bash
curl http://localhost:8000/metrics
```

Example response:

```json
{
  "p50_latency_ms": 1527.59,
  "p95_latency_ms": 21670.97,
  "error_rate_percent": 0.0,
  "cache_hit_rate_percent": 32.69,
  "total_requests": 52,
  "cache_hits": 17,
  "cache_misses": 35
}
```

---

## Reported Metrics

| Metric | Description |
|----------|-------------|
| p50_latency_ms | Median request latency |
| p95_latency_ms | 95th percentile latency |
| error_rate_percent | Percentage of failed requests |
| cache_hit_rate_percent | Cache efficiency |
| total_requests | Total processed requests |
| cache_hits | Successful cache lookups |
| cache_misses | Cache misses |

---

# ⚡ Cache Benchmark

Performance testing is available through

```
scripts/benchmark.py
```

Run:

```bash
python3 scripts/benchmark.py
```

---

## Benchmark Workflow [Cache Benchmark Results](BENCHMARK.md).

The benchmark performs:

1. 52 API requests
2. 25 unique questions
3. 27 repeated questions
4. Measures latency
5. Calculates p50
6. Calculates p95
7. Retrieves cache statistics
8. Generates final report

---

## Example Output

```text
🚀 Starting benchmark...

[1/52] 2158 ms
[2/52] 1465 ms
...

[26/52] 41 ms  ← Cache Hit
[27/52] 18 ms  ← Cache Hit

===================================
BENCHMARK RESULTS
===================================

Requests: 52

p50 Latency: 1418 ms

p95 Latency: 2168 ms

Cache Hit Rate: 32.69%
```

---

# Benchmark Without Cache

To obtain baseline performance:

Open

```
app/cache.py
```

Change

```python
TTLCache(ttl=300)
```

to

```python
TTLCache(ttl=0)
```

Restart the server

```bash
uvicorn app.main:app --reload
```

Run the benchmark again.

Finally, restore

```python
ttl=300
```

---

# 🐞 Debugging

---

## Structured Logs

The server outputs JSON logs similar to:

```json
{
    "asctime":"2026-07-12 13:37:03",
    "levelname":"INFO",
    "name":"rag_api",
    "message":"Request completed",
    "request_id":"demo-request",
    "status_code":200,
    "latency_ms":45.23
}
```

---

## Logging Levels

| Level | Description |
|---------|-------------|
| DEBUG | Embeddings, chunks, retrieval |
| INFO | API requests |
| WARNING | Retry attempts |
| ERROR | Exceptions |

Change logging level inside `.env`

```env
LOG_LEVEL=DEBUG
```

---

# Verifying Cache

First request

```bash
curl -X POST http://localhost:8000/ask \
-H "Content-Type: application/json" \
-d '{"question":"What is AI?","top_k":5}'
```

Expected latency:

```
≈2000 ms
```

(Cache Miss)

Repeat the exact same request.

Expected latency:

```
≈15 ms
```

(Cache Hit)

Verify metrics:

```bash
curl http://localhost:8000/metrics
```

Expected result:

```json
{
  "cache_hit_rate_percent":50.0
}
```

---

# Verifying Retry Logic

Disconnect from the internet or temporarily block OpenRouter.

Submit a request to `/ask`.

Expected logs:

```text
WARNING Retry attempt 1

WARNING Retry attempt 2

WARNING Retry attempt 3

ERROR Generation failed
```

---

# ✅ Next Step

The final section covers:

- Complete project structure
- Makefile commands
- Common issues
- Troubleshooting
- Support
- Educational goals

---

# 📁 Project Structure

```text
production_RAG/
│
├── app/
│   ├── main.py                # FastAPI application
│   ├── schemas.py             # Pydantic models
│   ├── generation.py          # LLM integration
│   ├── retrieval.py           # FAISS retrieval
│   ├── cache.py               # TTL cache
│   ├── observability.py       # Logging & metrics
│   └── reliability.py         # Retry logic
│
├── scripts/
│   ├── build_index.py         # Builds the FAISS index
│   └── benchmark.py           # Cache benchmark
│
├── tests/
│   ├── test_api.py
│   ├── test_prompt.py
│   ├── test_retrieval.py
│   └── test_reliability.py
│
├── data/                      # 10-K PDF reports
├── index/                     # Generated FAISS index
├── notebooks/                 # Research notebooks
├── evaluation/                # Retrieval evaluation
├── docs/
│   └── architecture.png
│
├── requirements.txt
├── Makefile
├── .env.example
└── README.md
```

---

# 🛠 Makefile Commands

The project includes several helper commands for common development tasks.

| Command | Description |
|----------|-------------|
| `make install` | Install Python dependencies |
| `make index` | Build the FAISS vector index |
| `make serve` | Start the FastAPI server |
| `make test` | Run all unit tests |
| `make smoke-test` | Perform a full post-clone validation |
| `make clean` | Remove temporary files and caches |

---

# ❗ Common Issues

## ModuleNotFoundError

### Error

```text
ModuleNotFoundError: No module named '...'
```

### Solution

Install project dependencies again:

```bash
pip install -r requirements.txt
```

---

## Connection Refused (Port 11434)

### Cause

The application is trying to connect to a local Ollama instance that is not running.

### Solution

Configure OpenRouter inside `.env`.

```env
OPENROUTER_API_KEY=sk-or-v1-your-key
OPENROUTER_MODEL=meta-llama/llama-3.2-3b-instruct:free
```

---

## OpenRouter Model Not Found

### Cause

The selected model is temporarily unavailable or rate-limited.

### Solution

Switch to another free model.

```env
OPENROUTER_MODEL=mistralai/mistral-7b-instruct:free
```

or

```env
OPENROUTER_MODEL=qwen/qwen-2-7b-instruct:free
```

---

## Retrieval Test Failure

### Error

```text
test_retrieval_meets_threshold
```

### Cause

The FAISS index cannot retrieve relevant chunks for some evaluation queries.

### Solution

Rebuild the index.

```bash
rm -rf index/

make index
```

---

## Server Fails to Start

### Cause

Port **8000** is already in use.

### Find the Process

```bash
lsof -i :8000
```

### Kill It

```bash
kill -9 <PID>
```

### Run on Another Port

```bash
uvicorn app.main:app --reload --port 8001
```

---

# 🔍 Troubleshooting Checklist

If something is not working as expected, verify the following:

- Python version is **3.10+**
- Virtual environment is activated
- Dependencies are installed
- `.env` exists
- OpenRouter API key is valid
- FAISS index has been built
- The FastAPI server is running
- The `/health` endpoint returns **200 OK**
- Unit tests complete successfully

---

# 💡 Development Workflow

Recommended order when setting up the project:

```text
Clone repository
        │
        ▼
Create virtual environment
        │
        ▼
Install dependencies
        │
        ▼
Configure .env
        │
        ▼
Build FAISS index
        │
        ▼
Run server
        │
        ▼
Run tests
        │
        ▼
Run benchmark
```

---

# 📈 Performance Notes

The application is optimized for repeated financial queries.

Current optimization techniques include:

- FAISS vector search
- SentenceTransformer embeddings
- TTL response cache
- Retry with exponential backoff
- Structured JSON logging
- Request tracing
- Runtime metrics collection

These optimizations significantly reduce repeated query latency while improving system reliability and observability.

---

# 📊 Observability Features

The API exposes runtime metrics through:

```text
GET /metrics
```

Tracked metrics include:

- Total requests
- Cache hits
- Cache misses
- Cache hit rate
- Median latency (p50)
- Tail latency (p95)
- Error rate

Every request also receives a unique `request_id` for distributed tracing across:

```text
Request
    │
    ▼
FastAPI
    │
    ▼
Cache
    │
    ▼
Retrieval
    │
    ▼
Generation
    │
    ▼
Response
```

---

# 🧪 Reliability

The generation layer uses **Retry with Exponential Backoff**.

If an LLM request fails due to:

- timeout
- temporary network issues
- transient API failures

the request is automatically retried before returning an error.

This greatly improves robustness when using external LLM providers.

---

# 🎯 Educational Objectives

This project demonstrates several production-oriented concepts commonly used in modern AI systems.

Topics include:

- Retrieval-Augmented Generation (RAG)
- Semantic search using FAISS
- Embedding generation with Sentence Transformers
- FastAPI backend development
- LLM integration through OpenRouter
- Prompt engineering
- Request validation with Pydantic
- Response caching
- Retry strategies
- Structured logging
- Observability
- Performance benchmarking
- Retrieval evaluation
- API testing
- Production-ready project organization

---

# 🤝 Contributing

Contributions are welcome.

If you would like to improve the project:

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Open a Pull Request.

Please ensure all tests pass before submitting changes.

---

# 📄 License

This project was developed for educational purposes.

You are free to modify and extend it for learning, experimentation, and research.

---

# 🙏 Acknowledgements

This project makes use of several outstanding open-source technologies:

- FastAPI
- FAISS
- Sentence Transformers
- OpenRouter
- Tenacity
- Cachetools
- Pydantic
- Pytest

Special thanks to the open-source community for maintaining these libraries.

---

# 📬 Support

If you encounter issues:

1. Check the **Common Issues** section.
2. Review the server logs.
3. Run:

```bash
make smoke-test
```

4. Execute the complete test suite:

```bash
make test
```

5. Verify your environment configuration and API credentials.

if you wanna test it out and dont have API_KEYS write to tg @tamerlann 
