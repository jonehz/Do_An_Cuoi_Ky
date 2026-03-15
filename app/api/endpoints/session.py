from fastapi import APIRouter, HTTPException
from app.models.session import SessionCreate, SessionResponse, SessionInfo
from app.utils.session_manager import SessionManager
from typing import List

router = APIRouter()
session_manager = SessionManager()

@router.post("/session/create", response_model=SessionResponse)
async def create_session(session_data: SessionCreate):
    """
    Tạo session mới cho người dùng
    - situation: tình huống mặc định (restaurant, interview, etc.)
    - user_id: optional nếu có user system
    """
    session_id = session_manager.create_session(
        situation=session_data.situation,
        user_id=session_data.user_id
    )
    
    return SessionResponse(
        session_id=session_id,
        situation=session_data.situation,
        created_at=session_manager.get_session(session_id).created_at,
        message="Session created successfully"
    )

@router.get("/session/{session_id}", response_model=SessionInfo)
async def get_session_info(session_id: str):
    """Lấy thông tin chi tiết của session"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return SessionInfo(
        session_id=session_id,
        situation=session.situation,
        created_at=session.created_at,
        last_active=session.last_active,
        message_count=len(session.history),
        user_id=session.user_id
    )

@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Xóa session"""
    success = session_manager.delete_session(session_id)
    if not success:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {"message": "Session deleted successfully"}

@router.get("/sessions", response_model=List[SessionInfo])
async def list_sessions(limit: int = 10, active_only: bool = False):
    """Liệt kê tất cả sessions"""
    sessions = session_manager.list_sessions(limit=limit, active_only=active_only)
    return sessions

@router.post("/session/{session_id}/reset")
async def reset_session(session_id: str):
    """Reset lịch sử hội thoại nhưng giữ nguyên session"""
    session = session_manager.reset_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "message": "Session reset successfully",
        "situation": session.situation
    }

@router.get("/session/{session_id}/stats")
async def get_session_stats(session_id: str):
    """Thống kê session cho việc đánh giá"""
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Tính toán các metrics
    total_turns = len(session.history)
    avg_response_time = session.calculate_avg_response_time()
    
    # Đếm số lần dùng mode
    mode_count = {}
    for entry in session.history:
        mode = entry.get("mode_used", "unknown")
        mode_count[mode] = mode_count.get(mode, 0) + 1
    
    return {
        "session_id": session_id,
        "total_turns": total_turns,
        "avg_response_time_ms": avg_response_time,
        "mode_distribution": mode_count,
        "duration_minutes": session.get_duration_minutes(),
        "situation": session.situation
    }