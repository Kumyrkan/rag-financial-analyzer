from cachetools import TTLCache
import hashlib
import threading

class ResponseCache:
    def __init__(self, maxsize=1024, ttl=300): # Храним до 1024 ответов, TTL 300 секунд (5 минут)
        self.cache = TTLCache(maxsize=maxsize, ttl=ttl)
        # self.cache = TTLCache(maxsize=maxsize, ttl=0)  # turn off cache for a while
        self.lock = threading.Lock()
        self.hits = 0
        self.misses = 0

    def get_or_set(self, query: str, generation_func, *args, **kwargs):
        # Создаем хэш от вопроса, чтобы использовать его как ключ
        query_hash = hashlib.md5(query.encode()).hexdigest()
        
        # Проверяем, есть ли ответ в кэше
        with self.lock:
            if query_hash in self.cache:
                self.hits += 1
                return self.cache[query_hash]
            self.misses += 1
        
        # Если нет (Cache Miss) - вызываем функцию генерации
        # (Важно: вызов делаем вне lock, чтобы не блокировать другие запросы)
        answer = generation_func(*args, **kwargs)
        
        # Сохраняем результат в кэш
        with self.lock:
            self.cache[query_hash] = answer
            
        return answer

    def get_stats(self):
        with self.lock:
            return {"hits": self.hits, "misses": self.misses}

# Глобальный экземпляр кэша для всего приложения
response_cache = ResponseCache()