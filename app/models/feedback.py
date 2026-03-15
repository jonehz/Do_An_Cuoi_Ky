from pydantic import BaseModel
from typing import Optional

class LearningFeedback(BaseModel):
    grammar: str
    pronunciation: str
    suggestion: str

class ChatResponse(BaseModel):
    session_id: str
    user_text: str
    chatbot_reply: str
    feedback: LearningFeedback
    mode_used: str
    processing_time_ms: float