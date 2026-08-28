import unittest
from unittest.mock import MagicMock
from app.reliability import generate_answer_with_retry

class TestReliability(unittest.TestCase):
    def test_retry_mechanism(self):
        # 1. Создаем "фейковую" функцию генерации (мок)
        mock_generator = MagicMock()
        
        # 2. Настраиваем её так: первые 2 раза падает, на 3-й возвращает "Success!"
        mock_generator.side_effect = [
            ConnectionError("Network down 1"),
            ConnectionError("Network down 2"),
            "Success!"
        ]
        
        # 3. Вызываем нашу функцию с ретраями
        result = generate_answer_with_retry(mock_generator, "dummy_query", "dummy_context")
        
        # 4. Проверяем, что функция вызвалась ровно 3 раза и в итоге вернула успех
        self.assertEqual(mock_generator.call_count, 3)
        self.assertEqual(result, "Success!")
        