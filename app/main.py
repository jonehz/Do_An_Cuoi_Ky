from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.endpoints import chat, session  # Import routers

app = FastAPI(
    title="English Speaking Chatbot API",
    description="API for English conversation practice with LLM and RAG",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(session.router, prefix="/api/v1", tags=["session"])

@app.get("/")
async def root():
    return {
        "message": "English Speaking Chatbot API",
        "status": "running",
        "llm_provider": settings.LLM_PROVIDER,
        "model": settings.LLM_MODEL
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "llm": "connected" if settings.GROQ_API_KEY else "missing key",
            "rag": "ready",
            "database": "connected"
        }
    }