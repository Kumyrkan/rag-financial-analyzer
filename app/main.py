import uuid
import time
import statistics
from fastapi import FastAPI, HTTPException, Header
from app.schemas import AskRequest, AnswerResponse
from app.retrieval import Retriever
from app.generation import Generator
from app.observability import ObservabilityMiddleware
from app.observability import metrics_store
from app.cache import response_cache
from app.reliability import generate_answer_with_retry

# Инициализируем сервер
app = FastAPI(title="SEC 10-K RAG Assistant")

# Загружаем наши "мозги" и "поиск"
# В реальности это может занять время, поэтому загружаем при старте
try:
    retriever = Retriever()
    generator = Generator()
    is_ready = True
except Exception as e:
    print(f"Error loading models: {e}")
    is_ready = False

@app.get("/health")
def health_check():
    """Проверка, что сам сервер запустился."""
    return {"status": "ok"}

@app.get("/ready")
def readiness_check():
    """Проверка, что база данных и ИИ загружены."""
    if is_ready:
        return {"ready": True}
    raise HTTPException(status_code=503, detail="Service not ready")


# my new endpoints
app.add_middleware(ObservabilityMiddleware)


@app.get("/metrics")
def get_metrics():
    # 1. Считаем latency (p50, p95)
    latencies = metrics_store.latencies
    p50, p95 = 0.0, 0.0
    if len(latencies) >= 2:
        quantiles = statistics.quantiles(latencies, n=20)
        p50 = quantiles[9]
        p95 = quantiles[18]

    # 2. Считаем error rate
    error_rate = (metrics_store.errors / metrics_store.total_requests * 100) if metrics_store.total_requests > 0 else 0.0

    # 3. Считаем Cache Hit Rate (ИСПРАВЛЕНИЕ)
    cache_stats = response_cache.get_stats()  # Берем hits и misses из глобального кэша
    total_cache_reqs = cache_stats["hits"] + cache_stats["misses"]
    
    if total_cache_reqs > 0:
        cache_hit_rate = (cache_stats["hits"] / total_cache_reqs) * 100
    else:
        cache_hit_rate = 0.0

    # 4. Возвращаем JSON
    return {
        "p50_latency_ms": round(p50, 2),
        "p95_latency_ms": round(p95, 2),
        "error_rate_percent": round(error_rate, 2),
        "cache_hit_rate_percent": round(cache_hit_rate, 2), # <-- Теперь тут будут реальные цифры!
        "total_requests": metrics_store.total_requests,
        "cache_hits": cache_stats["hits"],      # <-- Добавил для наглядности
        "cache_misses": cache_stats["misses"]   # <-- Добавил для наглядности
    }


# @app.post("/ask", response_model=AnswerResponse)
# def ask_question(request: AskRequest, x_request_id: str = Header(default=None)):
#     """Главный метод: Вопрос -> Поиск -> Ответ."""
    
#     # 1. Генерируем request_id, если его нет (нужно для Тамерлана)
#     req_id = x_request_id or str(uuid.uuid4())
#     # start_time = time.time()

#     # 2. Поиск (Retrieval)
#     # Талгат ага подготовил индекс, мы его вызываем
#     context_chunks = retriever.search(request.question, top_k=request.top_k)
    
#     if not context_chunks:
#         return AnswerResponse(
#             answer="I couldn't find any relevant information in the documents.",
#             sources=[],
#             confidence=0.0,
#             used_context=False
#         )

#     # 3. Генерация (Generation)
#     # Отправляем найденное в Ollama
#     answer_data = generator.generate_answer(request.question, context_chunks)

#     answer_data = response_cache.get_or_set(
#         request.question,
#         generate_answer_with_retry,  # Обертка с ретраями
#         generator.generate_answer,   # Сама функция генерации
#         request.question,            # Аргумент 1
#         context_chunks               # Аргумент 2
# )
    
#     # Логируем время (тоже пригодится Тамерлану)
#     # latency = time.time() - start_time
#     # print(f"REQ_ID: {req_id} | Latency: {latency:.2f}s")

#     return answer_data



@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: AskRequest, x_request_id: str = Header(default=None)):
    """Главный метод: Вопрос -> Поиск -> Ответ."""
    
    import time
    req_id = x_request_id or str(uuid.uuid4())
    
    # === ЭТАП 1: RETRIEVAL ===
    start_retrieval = time.time()
    context_chunks = retriever.search(request.question, top_k=request.top_k)
    retrieval_time = (time.time() - start_retrieval) * 1000
    print(f"⏱️ [{req_id}] RETRIEVAL: {retrieval_time:.2f}ms - found {len(context_chunks)} chunks")
    
    if not context_chunks:
        return AnswerResponse(
            answer="I couldn't find any relevant information in the documents.",
            sources=[],
            confidence=0.0,
            used_context=False
        )

    # === ЭТАП 2: GENERATION (OpenRouter) ===
    start_generation = time.time()
    
    # Обернем вызов с кэшем и ретраями
    answer_data = response_cache.get_or_set(
        request.question,
        generate_answer_with_retry,
        generator.generate_answer,
        request.question,
        context_chunks
    )
    
    generation_time = (time.time() - start_generation) * 1000
    print(f"⏱️ [{req_id}] GENERATION: {generation_time:.2f}ms")
    
    # === ИТОГО ===
    total_time = retrieval_time + generation_time
    print(f"️ [{req_id}] TOTAL: {total_time:.2f}ms")
    
    return answer_data