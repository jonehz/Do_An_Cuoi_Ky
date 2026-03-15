from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import uuid4

class SessionCreate(BaseModel):
    """Request body để tạo session"""
    situation: str = Field(..., description="Tình huống giao tiếp (restaurant, interview, etc.)")
    user_id: Optional[str] = Field(None, description="ID người dùng nếu có hệ thống users")

class SessionResponse(BaseModel):
    """Response khi tạo session thành công"""
    session_id: str
    situation: str
    created_at: datetime
    message: str

class SessionInfo(BaseModel):
    """Thông tin chi tiết của session"""
    session_id: str
    situation: str
    created_at: datetime
    last_active: datetime
    message_count: int
    user_id: Optional[str] = None

class MessageEntry(BaseModel):
    """Một turn trong hội thoại"""
    user_input: str
    bot_response: str
    timestamp: datetime
    mode_used: str
    response_time_ms: Optional[float] = None
    feedback: Optional[str] = None
    retrieved_context: Optional[str] = None

class Session(BaseModel):
    """Model chính cho session trong memory"""
    session_id: str = Field(default_factory=lambda: str(uuid4()))
    situation: str
    user_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    last_active: datetime = Field(default_factory=datetime.now)
    history: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}
    
    class Config:
        arbitrary_types_allowed = True
    
    def add_message(self, user_input: str, bot_response: str, mode_used: str, 
                   response_time_ms: float = None, feedback: str = None, 
                   retrieved_context: str = None):
        """Thêm một message vào history"""
        self.history.append({
            "user_input": user_input,
            "bot_response": bot_response,
            "timestamp": datetime.now(),
            "mode_used": mode_used,
            "response_time_ms": response_time_ms,
            "feedback": feedback,
            "retrieved_context": retrieved_context
        })
        self.last_active = datetime.now()
    
    def get_recent_history(self, n: int = 5) -> List[Dict]:
        """Lấy n messages gần nhất"""
        return self.history[-n:]
    
    def calculate_avg_response_time(self) -> float:
        """Tính thời gian phản hồi trung bình"""
        times = [msg.get("response_time_ms", 0) for msg in self.history 
                if msg.get("response_time_ms")]
        return sum(times) / len(times) if times else 0
    
    def get_duration_minutes(self) -> float:
        """Tính thời lượng session tính bằng phút"""
        if not self.history:
            return 0
        first_msg = self.history[0]["timestamp"]
        last_msg = self.history[-1]["timestamp"]
        return (last_msg - first_msg).total_seconds() / 60