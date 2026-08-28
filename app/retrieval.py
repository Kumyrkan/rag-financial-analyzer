import faiss
import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

# Пути к файлам Талгата
BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_PATH = BASE_DIR / "data" / "index" / "vector_index.faiss"
STORE_PATH = BASE_DIR / "data" / "index" / "chunk_store.json"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

class Retriever:
    def __init__(self):
        # Загружаем ту же модель, что у Талгата
        self.model = SentenceTransformer(MODEL_NAME)
        # Загружаем индекс
        self.index = faiss.read_index(str(INDEX_PATH))
        # Загружаем тексты
        with open(STORE_PATH, "r", encoding="utf-8") as f:
            self.chunk_store = json.load(f)

    def search(self, query: str, top_k: int = 5):
        # 1. Превращаем вопрос в вектор
        q_vec = self.model.encode([query]).astype("float32")
        # 2. Нормализуем (как у Талгата)
        faiss.normalize_L2(q_vec)
        # 3. Ищем в FAISS
        distances, indices = self.index.search(q_vec, top_k)
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1: # FAISS возвращает -1, если ничего не нашел
                chunk = self.chunk_store[idx]
                # Добавляем оценку уверенности (дистанцию)
                chunk["score"] = float(distances[0][i])
                results.append(chunk)
        return results