from functools import lru_cache
from fastapi import Request, HTTPException
from app.services.llm_service import LLMService
from app.services.simple_rag_service import RAGService
from app.services.stt_service import STTService
from app.services.tts_service import TTSService
from app.services.evaluation_service import EvaluationService
from app.utils.session_manager import SessionManager
from app.core.config import settings

@lru_cache()
def get_settings():
    """Get cached settings"""
    return settings

@lru_cache()
def get_session_manager() -> SessionManager:
    """Singleton cho SessionManager"""
    return SessionManager(session_timeout_minutes=30)

@lru_cache()
def get_llm_service() -> LLMService:
    """Singleton cho LLMService"""
    return LLMService()

@lru_cache()
def get_rag_service() -> RAGService:
    """Singleton cho RAGService"""
    return RAGService()

@lru_cache()
def get_stt_service() -> STTService:
    """Singleton cho STTService"""
    return STTService()

@lru_cache()
def get_tts_service() -> TTSService:
    """Singleton cho TTSService"""
    return TTSService()

@lru_cache()
def get_evaluation_service() -> EvaluationService:
    """Singleton cho EvaluationService"""
    return EvaluationService()

async def verify_session(session_id: str, request: Request):
    """Middleware để verify session"""
    session_manager = get_session_manager()
    session = session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

async def get_current_user(request: Request):
    """Get current user từ header/token (optional)"""
    # Implement nếu có auth system
    api_key = request.headers.get("X-API-Key")
    if api_key:
        # Verify API key logic here
        pass
    return None