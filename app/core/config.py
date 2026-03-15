from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # API Keys
    GROQ_API_KEY: str
    GEMINI_API_KEY: str
    OPENAI_API_KEY: str
    
    # Model configs
    LLM_PROVIDER: str = "groq"  # hoặc "gemini"
    LLM_MODEL: str = "llama3-8b-8192"  # Groq Llama 3
    EMBEDDING_MODEL: str = "text-embedding-3-small"  # OpenAI embedding
    
    # RAG config
    CHROMA_DB_PATH: str = "data/chromadb"
    TOP_K_RETRIEVAL: int = 3
    
    # STT config
    WHISPER_MODEL: str = "whisper-1"
    
    class Config:
        env_file = ".env"

settings = Settings()