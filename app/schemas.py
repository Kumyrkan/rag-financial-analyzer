from pydantic import BaseModel, Field
from typing import List, Optional

# Что мы ждем от пользователя
class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500, example="What was Apple's revenue in 2025?")
    top_k: int = Field(default=5, ge=1, le=10)

# Как выглядит один источник в ответе
class Source(BaseModel):
    file: str
    page: int
    section: str

# Что мы отдаем пользователю
class AnswerResponse(BaseModel):
    answer: str
    sources: List[Source]
    confidence: float
    used_context: bool