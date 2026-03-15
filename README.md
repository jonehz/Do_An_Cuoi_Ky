backend/
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── chat.py          # Endpoint chính
│   │   │   └── session.py        # Quản lý session
│   │   └── dependencies.py        # DI containers
│   ├── core/
│   │   ├── config.py              # Settings (API keys, configs)
│   │   └── constants.py           # Prompt templates, constants
│   ├── services/
│   │   ├── llm_service.py         # Groq/Gemini integration
│   │   ├── rag_service.py         # ChromaDB + LangChain
│   │   ├── stt_service.py          # Whisper API
│   │   ├── tts_service.py          # Edge-TTS
│   │   └── evaluation_service.py   # WER, pronunciation feedback
│   ├── models/
│   │   ├── chat.py                 # Pydantic models
│   │   └── session.py              # Session models
│   ├── utils/
│   │   └── session_manager.py      # Redis/dict session management
│   └── main.py                      # FastAPI app
├── data/
│   ├── knowledge_base/              # Raw data cho RAG
│   └── chromadb/                     # Local ChromaDB storage
├── .env                              # API keys
└── requirements.txt 

python.exe -m pip install --upgrade pip