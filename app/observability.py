import time
import uuid
import logging
import threading
from pythonjsonlogger import jsonlogger
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

# --- 1. JSON LOGGER SETUP ---
logger = logging.getLogger("rag_api")
log_handler = logging.StreamHandler()
# Formats logs as JSON, automatically including the request_id if passed in 'extra'
formatter = jsonlogger.JsonFormatter("%(asctime)s %(levelname)s %(name)s %(message)s %(request_id)s")
log_handler.setFormatter(formatter)
logger.addHandler(log_handler)
logger.setLevel(logging.INFO)

# --- 2. METRICS STORAGE (Thread-safe) ---
class MetricsStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.latencies = []
        self.errors = 0
        self.total_requests = 0

    def record(self, latency_ms: float, status_code: int):
        with self.lock:
            self.latencies.append(latency_ms)
            self.total_requests += 1
            if status_code >= 500:
                self.errors += 1

metrics_store = MetricsStore()

# --- 3. FASTAPI MIDDLEWARE ---
class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 1. Get B's request_id from headers, or generate a new one
        request_id = request.headers.get("x-request-id", str(uuid.uuid4()))
        request.state.request_id = request_id
        
        start_time = time.time()
        
        # 2. Log start with request_id
        logger.info("Request started", extra={"request_id": request_id, "path": request.url.path})
        
        response = await call_next(request)
        
        # 3. Calculate latency and record it for /metrics
        process_time_ms = (time.time() - start_time) * 1000
        metrics_store.record(process_time_ms, response.status_code)
        
        # 4. Log completion with request_id and latency
        logger.info("Request completed", extra={
            "request_id": request_id,
            "status_code": response.status_code,
            "latency_ms": round(process_time_ms, 2)
        })
        
        response.headers["X-Process-Time"] = str(process_time_ms)
        return response