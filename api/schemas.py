from pydantic import BaseModel
from typing import List, Optional


class ChatRequest(BaseModel):
    query: str
    chat_history: Optional[List] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[str] = []


class DeleteResponse(BaseModel):
    success: bool
    message: str


class HealthResponse(BaseModel):
    status: str
    version: str
    langsmith: bool
    phoenix: bool
