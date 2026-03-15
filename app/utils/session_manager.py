from typing import Dict, List, Optional
from datetime import datetime, timedelta
from app.models.session import Session
import threading
import time

class SessionManager:
    def __init__(self, session_timeout_minutes: int = 30):
        self.sessions: Dict[str, Session] = {}
        self.session_timeout = session_timeout_minutes
        self._lock = threading.Lock()
        
        # Start cleanup thread
        self._start_cleanup_thread()
    
    def create_session(self, situation: str, user_id: Optional[str] = None) -> str:
        """Tạo session mới"""
        with self._lock:
            session = Session(situation=situation, user_id=user_id)
            self.sessions[session.session_id] = session
            return session.session_id
    
    def get_session(self, session_id: str) -> Optional[Session]:
        """Lấy session theo ID"""
        with self._lock:
            session = self.sessions.get(session_id)
            if session:
                session.last_active = datetime.now()
            return session
    
    def get_history(self, session_id: str) -> List[Dict]:
        """Lấy lịch sử hội thoại"""
        session = self.get_session(session_id)
        if session:
            return session.history
        return []
    
    def update_history(self, session_id: str, user_input: str, bot_response: str,
                      mode_used: str = "llm_only", response_time_ms: float = None,
                      feedback: str = None, retrieved_context: str = None):
        """Cập nhật lịch sử với đầy đủ thông tin"""
        with self._lock:
            session = self.sessions.get(session_id)
            if session:
                session.add_message(
                    user_input=user_input,
                    bot_response=bot_response,
                    mode_used=mode_used,
                    response_time_ms=response_time_ms,
                    feedback=feedback,
                    retrieved_context=retrieved_context
                )
                return True
        return False
    
    def delete_session(self, session_id: str) -> bool:
        """Xóa session"""
        with self._lock:
            if session_id in self.sessions:
                del self.sessions[session_id]
                return True
        return False
    
    def list_sessions(self, limit: int = 10, active_only: bool = False) -> List[Dict]:
        """Liệt kê sessions"""
        with self._lock:
            sessions = []
            cutoff = datetime.now() - timedelta(minutes=self.session_timeout)
            
            for session_id, session in list(self.sessions.items())[-limit:]:
                if active_only and session.last_active < cutoff:
                    continue
                    
                sessions.append({
                    "session_id": session_id,
                    "situation": session.situation,
                    "created_at": session.created_at,
                    "last_active": session.last_active,
                    "message_count": len(session.history),
                    "user_id": session.user_id
                })
            
            return sessions
    
    def reset_session(self, session_id: str) -> Optional[Session]:
        """Reset lịch sử nhưng giữ session"""
        with self._lock:
            session = self.sessions.get(session_id)
            if session:
                session.history = []
                session.last_active = datetime.now()
                return session
        return None
    
    def cleanup_expired_sessions(self):
        """Dọn dẹp sessions hết hạn"""
        with self._lock:
            cutoff = datetime.now() - timedelta(minutes=self.session_timeout)
            expired = [
                sid for sid, session in self.sessions.items()
                if session.last_active < cutoff
            ]
            for sid in expired:
                del self.sessions[sid]
            
            if expired:
                print(f"Cleaned up {len(expired)} expired sessions")
    
    def _start_cleanup_thread(self):
        """Khởi động thread dọn dẹp tự động"""
        def cleanup_loop():
            while True:
                time.sleep(300)  # 5 phút dọn 1 lần
                self.cleanup_expired_sessions()
        
        thread = threading.Thread(target=cleanup_loop, daemon=True)
        thread.start()
    
    def get_session_stats(self) -> Dict:
        """Thống kê tổng quan về sessions"""
        with self._lock:
            total_sessions = len(self.sessions)
            active_sessions = sum(
                1 for s in self.sessions.values()
                if s.last_active > datetime.now() - timedelta(minutes=5)
            )
            total_messages = sum(len(s.history) for s in self.sessions.values())
            
            # Thống kê theo tình huống
            situation_stats = {}
            for session in self.sessions.values():
                situation_stats[session.situation] = situation_stats.get(session.situation, 0) + 1
            
            return {
                "total_sessions": total_sessions,
                "active_sessions": active_sessions,
                "total_messages": total_messages,
                "situation_distribution": situation_stats,
                "avg_messages_per_session": total_messages / total_sessions if total_sessions > 0 else 0
            }