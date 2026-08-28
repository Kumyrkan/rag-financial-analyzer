import requests
import json
from app.schemas import AnswerResponse, Source

class Generator:
    PROMPT_VERSION = "rag_financial_v1"
    
    def __init__(self, model_name="llama3.2:3b"):
        # Возвращаем локальный адрес Ollama
        self.model_name = model_name
        self.url = "http://localhost:11434/api/generate"

    def generate_answer(self, question: str, context_chunks: list) -> AnswerResponse:
        # 1. Собираем текст из чанков для промпта
        context_text = "\n\n".join([
            f"Source: {c['metadata']['source_file']}, Page: {c['metadata']['page']}\nContent: {c['text']}" 
            for c in context_chunks
        ])

        # 2. Системный промпт (с твоими правками про компании)
        system_prompt = f"""
        You are a professional financial analyst. Use the following context to answer the user's question.
        Guidelines:
        1. Answer ONLY using the provided context. 
        2. If the answer is not in the context, say "I don't know based on the documents".
        3. Be precise with numbers and dates.
        4. When mentioning a number, always specify which company it belongs to based on the source file name.
        5. Return your answer in JSON format exactly matching this schema:
           {{
             "answer": "your text answer here",
             "confidence": 0.95,
             "used_context": true
           }}
        
        Context:
        {context_text}
        """

        # 3. Payload для локальной Ollama
        payload = {
            "model": self.model_name,
            "prompt": f"{system_prompt}\n\nUser Question: {question}",
            "stream": False,
            "format": "json"  # Обязательно для структурированного вывода
        }

        try:
            # Делаем запрос к локальному серверу Ollama
            response = requests.post(self.url, json=payload, timeout=30)
            response.raise_for_status()
            res_data = response.json()
            
            # Парсим ответ
            ai_output = json.loads(res_data['response'])
            
            # Формируем список источников
            sources = [
                Source(
                    file=c['metadata']['source_file'], 
                    page=c['metadata']['page'], 
                    section=c['metadata']['section_title']
                ) for c in context_chunks
            ]

            return AnswerResponse(
                answer=ai_output.get('answer', "No answer field in AI response"),
                sources=sources,
                confidence=ai_output.get('confidence', 0.85),
                used_context=ai_output.get('used_context', True)
            )
            
        except Exception as e:
            # Fallback на случай ошибки
            return AnswerResponse(
                answer=f"Error during generation: {str(e)}",
                sources=[],
                confidence=0.0,
                used_context=False
            )











# import os
# import json
# from openai import OpenAI
# from dotenv import load_dotenv
# from app.schemas import AnswerResponse, Source

# # Загружаем переменные окружения
# load_dotenv()

# class Generator:
#     PROMPT_VERSION = "rag_financial_v1"
    
#     def __init__(self, model_name=None):
#         # === OLLAMA (закомментировано) ===
#         # self.model_name = model_name or "llama3.2:3b"
#         # self.url = "http://localhost:11434/api/generate"  # Адрес Ollama
        
#         # === OPENROUTER (активно) ===
#         self.model_name = model_name or os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.2-3b-instruct:free")
#         self.client = OpenAI(
#             base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
#             api_key=os.getenv("OPENROUTER_API_KEY", "dummy_key")
#         )

#     def generate_answer(self, question: str, context_chunks: list) -> AnswerResponse:
#         # 1. Собираем текст из чанков для промпта
#         context_text = "\n\n".join([f"Source: {c['metadata']['source_file']}, Page: {c['metadata']['page']}\nContent: {c['text']}" for c in context_chunks])

#         # 2. Пишем системный промпт (самое важное!)
#         system_prompt = f"""
#         You are a professional financial analyst. Use the following context to answer the user's question.
#         Guidelines:
#         1. Answer ONLY using the provided context. 
#         2. If the answer is not in the context, say "I don't know based on the documents".
#         3. Be precise with numbers and dates.
#         4. Return your answer in JSON format exactly matching this schema:
#            {{
#              "answer": "your text answer here",
#              "confidence": 0.95,
#              "used_context": true
#            }}
#         "When mentioning a number, always specify which company it belongs to based on the source file name."
        
#         Context:
#         {context_text}
#         """

#         # === OLLAMA (закомментировано) ===
#         # payload = {
#         #     "model": self.model_name,
#         #     "prompt": f"{system_prompt}\n\nUser Question: {question}",
#         #     "stream": False,
#         #     "format": "json"  # Просим Ollama сразу выдать JSON
#         # }
#         # 
#         # try:
#         #     response = requests.post(self.url, json=payload)
#         #     response.raise_for_status()
#         #     res_data = response.json()
#         #     
#         #     # Парсим ответ от Ollama
#         #     ai_output = json.loads(res_data['response'])
        
#         # === OPENROUTER (активно) ===
#         try:
#             response = self.client.chat.completions.create(
#                 model=self.model_name,
#                 messages=[
#                     {"role": "system", "content": system_prompt},
#                     {"role": "user", "content": f"User Question: {question}"}
#                 ],
#                 temperature=0.3,
#                 max_tokens=500
#             )
            
#             # Парсим ответ от OpenRouter
#             ai_output = json.loads(response.choices[0].message.content)
            
#             # Формируем список источников
#             sources = [
#                 Source(file=c['metadata']['source_file'], page=c['metadata']['page'], section=c['metadata']['section_title'])
#                 for c in context_chunks
#             ]

#             return AnswerResponse(
#                 answer=ai_output['answer'],
#                 sources=sources,
#                 confidence=ai_output.get('confidence', 0.85),
#                 used_context=ai_output.get('used_context', True)
#             )
#         except Exception as e:
#             # Если всё сломалось (Reliability pattern - fallback)
#             return AnswerResponse(
#                 answer=f"Error during generation: {str(e)}",
#                 sources=[],
#                 confidence=0.0,
#                 used_context=False
#             )