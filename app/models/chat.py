from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class ModeType(str, Enum):
    LLM_ONLY = "llm_only"
    LLM_RAG = "llm_rag"

class SituationType(str, Enum):
    RESTAURANT = "restaurant"
    INTERVIEW = "interview"
    DIRECTION = "direction"
    SHOPPING = "shopping"
    HOTEL = "hotel"

class PronunciationFeedback(BaseModel):
    """Feedback chi tiết về phát âm"""
    accuracy_score: float = Field(..., ge=0, le=1)
    wrong_words: List[Dict[str, Any]] = []
    overall_feedback: str

class FeedbackDetail(BaseModel):
    """Feedback tổng hợp"""
    grammar: Optional[str] = None
    pronunciation: Optional[PronunciationFeedback] = None
    suggestion: Optional[str] = None
    vocabulary: Optional[str] = None

class ChatRequest(BaseModel):
    """Request cho endpoint chat"""
    session_id: str
    situation: SituationType
    mode: ModeType
    text_input: Optional[str] = None  # Cho phép nhập text thay vì audio
    audio_data: Optional[str] = None  # base64 audio nếu có

class ChatResponse(BaseModel):
    """Response từ endpoint chat"""
    session_id: str
    user_text: str
    chatbot_reply: str
    chatbot_audio: Optional[str] = None  # base64 audio
    feedback: FeedbackDetail
    mode_used: ModeType
    retrieved_context: Optional[str] = None
    processing_time_ms: float
    timestamp: datetime = Field(default_factory=datetime.now)

class ChatHistoryResponse(BaseModel):
    """Response cho lịch sử chat"""
    session_id: str
    situation: str
    messages: List[Dict[str, Any]]
    total_messages: int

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
    timestamp: datetime = datetime.now()