import pytest
from fastapi.testclient import TestClient
from app.main import app
import base64

client = TestClient(app)

def test_create_session():
    """Test tạo session mới"""
    response = client.post(
        "/api/v1/session/create",
        json={"situation": "restaurant"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert data["situation"] == "restaurant"

def test_chat_endpoint():
    """Test chat endpoint"""
    # Tạo session trước
    session_resp = client.post(
        "/api/v1/session/create",
        json={"situation": "restaurant"}
    )
    session_id = session_resp.json()["session_id"]
    
    # Test chat với text input
    response = client.post(
        "/api/v1/chat",
        data={
            "session_id": session_id,
            "situation": "restaurant",
            "mode": "llm_only",
            "text_input": "I would like to order pizza"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "chatbot_reply" in data
    assert "feedback" in data

def test_session_info():
    """Test lấy thông tin session"""
    # Tạo session
    session_resp = client.post(
        "/api/v1/session/create",
        json={"situation": "interview"}
    )
    session_id = session_resp.json()["session_id"]
    
    # Lấy thông tin
    response = client.get(f"/api/v1/session/{session_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == session_id
    assert data["situation"] == "interview"

def test_mode_comparison():
    """Test so sánh 2 modes"""
    session_id = "test_comparison_session"
    
    # Test LLM only
    response_only = client.post(
        "/api/v1/chat",
        data={
            "session_id": session_id,
            "situation": "restaurant",
            "mode": "llm_only",
            "text_input": "Hello, I'm hungry"
        }
    )
    
    # Test LLM + RAG
    response_rag = client.post(
        "/api/v1/chat",
        data={
            "session_id": session_id,
            "situation": "restaurant",
            "mode": "llm_rag",
            "text_input": "Hello, I'm hungry"
        }
    )
    
    assert response_only.status_code == 200
    assert response_rag.status_code == 200
    
    data_only = response_only.json()
    data_rag = response_rag.json()
    
    assert data_only["mode_used"] == "llm_only"
    assert data_rag["mode_used"] == "llm_rag"

def test_invalid_session():
    """Test với session không tồn tại"""
    response = client.get("/api/v1/session/invalid_session_123")
    assert response.status_code == 404