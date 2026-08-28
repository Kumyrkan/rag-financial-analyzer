from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_ask_apple_revenue():
    # Тест на знание факта (который мы уже проверили)
    response = client.post("/ask", json={"question": "What was Apple revenue in 2025?"})
    assert response.status_code == 200
    data = response.json()
    assert "416,161" in data["answer"]
    assert len(data["sources"]) > 0

def test_out_of_context():
    # Тест на отказ отвечать (не про Apple)
    response = client.post("/ask", json={"question": "How to make a pizza?"})
    assert response.status_code == 200
    data = response.json()
    # Проверяем, что модель честно призналась, что не знает
    assert "don't know" in data["answer"].lower() or "not found" in data["answer"].lower()

def test_empty_question():
    # Тест на валидацию (FastAPI должен выдать 422)
    response = client.post("/ask", json={"question": ""})
    assert response.status_code == 422

def test_specific_financial_metric():
    response = client.post("/ask", json={"question": "What was the net income in 2025?"})
    assert response.status_code == 200
    answer = response.json()["answer"]
    # Проверяем, что в ответе есть либо цифра, либо знак доллара, либо слово million
    assert any(char.isdigit() for char in answer) or "$" in answer or "million" in answer.lower()

def test_prompt_version_header():
    # Проверка, что запрос вообще проходит с топ-к
    response = client.post("/ask", json={"question": "Summarize risk factors", "top_k": 3})
    assert response.status_code == 200
    assert len(response.json()["sources"]) <= 3

import pytest

@pytest.mark.parametrize("company_query", [
    "Tesla's automotive revenue",
    "Nvidia's data center growth",
    "Microsoft's cloud services (Azure) performance",
    "Amazon's net income"
])
def test_all_companies_presence(company_query):
    response = client.post("/ask", json={"question": company_query, "top_k": 5})
    assert response.status_code == 200
    data = response.json()
    
    answer = data["answer"].lower()
    
    # Умная проверка: 
    # ЛИБО в ответе есть цифра/знак валюты (значит нашли данные)
    # ЛИБО модель честно призналась, что данных нет (отработал Grounding)
    has_finance_info = any(char.isdigit() for char in answer) or "$" in answer
    is_honest_refusal = "don't know" in answer or "no information" in answer or "not mentioned" in answer
    
    assert has_finance_info or is_honest_refusal, f"Model gave weird short answer: {answer}"
    assert len(data["sources"]) > 0

def test_missing_company():
    response = client.post("/ask", json={"question": "What was Google's revenue in 2025?"})
    # Ожидаем, что retriever найдет что-то отдаленно похожее, 
    # но промпт заставит LLM сказать "I don't know"
    assert "don't know" in response.json()["answer"].lower() or "not found" in response.json()["answer"].lower()