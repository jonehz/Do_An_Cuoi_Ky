from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.llm_service import LLMService
from app.services.simple_rag_service import SimpleRAGService
from app.services.stt_service import STTService
from app.services.tts_service import TTSService
from app.utils.session_manager import SessionManager
from app.models.chat import ChatRequest, ChatResponse

router = APIRouter()
llm_service = LLMService()
rag_service = SimpleRAGService()
stt_service = STTService()
tts_service = TTSService()
session_manager = SessionManager()

@router.post("/chat", response_model=ChatResponse)
async def chat(
    session_id: str = Form(...),
    situation: str = Form(...),
    mode: str = Form(...),
    audio: UploadFile = File(...)
):
    try:
        # 1. STT: Chuyển giọng nói thành text
        audio_bytes = await audio.read()
        user_text = await stt_service.transcribe(audio_bytes)
        
        # 2. Lấy session history
        history = session_manager.get_history(session_id)
        
        # 3. Xử lý theo mode
        if mode == "llm_only":
            # LLM only
            response = await llm_service.generate_response(
                user_input=user_text,
                history=history,
                situation=situation,
                mode="llm_only"
            )
            
        else:  # llm_rag
            # Retrieve context từ RAG
            context = await rag_service.retrieve_context(
                query=user_text,
                situation=situation
            )
            
            # Generate với context
            response = await llm_service.generate_response(
                user_input=user_text,
                history=history,
                situation=situation,
                mode="llm_rag",
                retrieved_context=context
            )
        
        # 4. TTS: Chuyển reply thành giọng nói
        audio_response = await tts_service.synthesize(response["reply"])
        
        # 5. Update history
        session_manager.update_history(
            session_id, 
            user_text, 
            response["reply"]
        )
        
        # 6. Trả về response
        return ChatResponse(
            session_id=session_id,
            user_text=user_text,
            chatbot_reply=response["reply"],
            chatbot_audio=audio_response,
            feedback=response["feedback"],
            mode_used=mode,
            retrieved_context=context if mode == "llm_rag" else None
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))