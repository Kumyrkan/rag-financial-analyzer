import logging
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logger = logging.getLogger("rag_api")

def _log_retry(retry_state):
    """Логгируем каждую попытку ретрая в наш JSON-логгер."""
    logger.warning(
        f"LLM call failed. Retrying... Attempt {retry_state.attempt_number}",
        extra={"attempt": retry_state.attempt_number}
    )

# Декоратор, который мы будем надевать на функцию генерации
@retry(
    stop=stop_after_attempt(3), # Максимум 3 попытки
    wait=wait_exponential(multiplier=1, min=2, max=10), # Ждем 2с, 4с, 8с
    retry=retry_if_exception_type((ConnectionError, TimeoutError, Exception)), # Ретраим при ошибках сети
    before_sleep=_log_retry
)
def generate_answer_with_retry(generator_func, *args, **kwargs):
    """
    Обертка над функцией генерации B.
    Если generate_answer упадет с ошибкой, tenacity автоматически попробует снова.
    """
    return generator_func(*args, **kwargs)