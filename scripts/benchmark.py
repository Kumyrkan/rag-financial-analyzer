import httpx
import time
import statistics

# 50 вопросов. ОБЯЗАТЕЛЬНО добавь дубликаты, чтобы кэш сработал!
QUESTIONS = [
    # === APPLE (AAPL) ===
    "What was Apple's total revenue in fiscal year 2025?",
    "What were Apple's net sales for the iPhone in 2025?",
    "How much did Apple spend on research and development in 2025?",
    "What is Apple's gross margin percentage for 2025?",
    "What are the main risk factors mentioned in Apple's 10-K?",
    
    # === MICROSOFT (MSFT) ===
    "What was Microsoft's total revenue in fiscal year 2025?",
    "How much revenue did Microsoft Azure generate in 2025?",
    "What is Microsoft's cloud services revenue for 2025?",
    "What are the key business segments of Microsoft?",
    "What risks does Microsoft face regarding competition?",
    
    # === AMAZON (AMZN) ===
    "What was Amazon's total net sales in 2025?",
    "How much revenue did AWS (Amazon Web Services) generate in 2025?",
    "What percentage of Amazon's revenue comes from AWS?",
    "What were Amazon's operating income for 2025?",
    "What are the main risks for Amazon's e-commerce business?",
    
    # === NVIDIA (NVDA) ===
    "What was NVIDIA's total revenue in fiscal year 2025?",
    "How much revenue did NVIDIA's data center segment generate?",
    "What is NVIDIA's gross margin for 2025?",
    "What are NVIDIA's main product categories?",
    "What risks does NVIDIA face regarding AI chip demand?",
    
    # === TESLA (TSLA) ===
    "What was Tesla's total revenue in 2025?",
    "How many vehicles did Tesla deliver in 2025?",
    "What is Tesla's automotive gross margin?",
    "What were Tesla's energy generation and storage revenue?",
    "What are the main risks for Tesla's production?",
    
    # === ДУБЛИКАТЫ (Cache Hits) - повторяем вопросы ===
    "What was Apple's total revenue in fiscal year 2025?",  # Cache Hit
    "What was Microsoft's total revenue in fiscal year 2025?",  # Cache Hit
    "What was Amazon's total net sales in 2025?",  # Cache Hit
    "What was NVIDIA's total revenue in fiscal year 2025?",  # Cache Hit
    "What was Tesla's total revenue in 2025?",  # Cache Hit
    
    # === ОБЩИЕ ВОПРОСЫ ПО КОМПАНИЯМ ===
    "Which company had the highest revenue in 2025?",
    "Compare the R&D spending of Apple and Microsoft",
    "What are the common risk factors across all tech companies?",
    "Which company has the best gross margin?",
    "How does AWS revenue compare to Azure revenue?",
    
    # === ЕЩЕ ДУБЛИКАТЫ для большего cache hit rate ===
    "What were Apple's net sales for the iPhone in 2025?",  # Cache Hit
    "How much revenue did Microsoft Azure generate in 2025?",  # Cache Hit
    "How much revenue did AWS (Amazon Web Services) generate in 2025?",  # Cache Hit
    "How much revenue did NVIDIA's data center segment generate?",  # Cache Hit
    "How many vehicles did Tesla deliver in 2025?",  # Cache Hit
    
    # === ДОПОЛНИТЕЛЬНЫЕ ВОПРОСЫ ===
    "What is Apple's strategy for services revenue?",
    "What are Microsoft's AI investment plans?",
    "What is Amazon's approach to international expansion?",
    "What is NVIDIA's position in the AI chip market?",
    "What is Tesla's plan for autonomous driving?",
    
    # === ФИНАЛЬНЫЕ ДУБЛИКАТЫ (всего ~50% cache hits) ===
    "What was Apple's total revenue in fiscal year 2025?",  # Cache Hit #3
    "What was Microsoft's total revenue in fiscal year 2025?",  # Cache Hit #3
    "What was Amazon's total net sales in 2025?",  # Cache Hit #3
    "What was NVIDIA's total revenue in fiscal year 2025?",  # Cache Hit #3
    "What was Tesla's total revenue in 2025?",  # Cache Hit #3
    "How much revenue did AWS (Amazon Web Services) generate in 2025?",  # Cache Hit #3
    "What were Apple's net sales for the iPhone in 2025?",  # Cache Hit #3
] 

def run_benchmark():
    latencies = []
    print(f"🚀 Starting benchmark with {len(QUESTIONS)} requests...")
    
    for i, q in enumerate(QUESTIONS):
        start = time.time()
        try:
            # Отправляем запрос на твой локальный сервер
            response = httpx.post(
                "http://localhost:8000/ask", 
                json={"question": q, "top_k": 5},
                timeout=30.0
            )
            latency_ms = (time.time() - start) * 1000
            latencies.append(latency_ms)
            print(f"[{i+1}/{len(QUESTIONS)}] {latency_ms:.2f} ms - {response.status_code}")
        except Exception as e:
            print(f"[{i+1}] Error: {e}")
            
    if len(latencies) >= 2:
        quantiles = statistics.quantiles(latencies, n=100)
        print("\n" + "="*40)
        print("📊 BENCHMARK RESULTS")
        print("="*40)
        print(f"Total Requests: {len(latencies)}")
        print(f"p50 Latency: {quantiles[49]:.2f} ms")
        print(f"p95 Latency: {quantiles[94]:.2f} ms")
        
        # Забираем статистику кэша из твоего эндпоинта
        metrics = httpx.get("http://localhost:8000/metrics").json()
        print(f"Cache Hit Rate: {metrics.get('cache_hit_rate_percent', 0):.2f}%")
        print("="*40)

if __name__ == "__main__":
    run_benchmark()