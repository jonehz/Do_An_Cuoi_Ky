from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from app.core.config import settings
from app.core.constants import LLM_ONLY_PROMPT, LLM_RAG_PROMPT, TEACHER_SYSTEM_PROMPT, FEW_SHOT_EXAMPLES
import json
import time
from typing import Dict, List, Optional
import re

class LLMService:
    def __init__(self):
        """Khởi tạo LLM service với cấu hình teacher"""
        try:
            if settings.LLM_PROVIDER == "groq":
                self.llm = ChatGroq(
                    temperature=0.7,
                    groq_api_key=settings.GROQ_API_KEY,
                    model_name=settings.LLM_MODEL,
                    max_retries=2,
                    request_timeout=30
                )
                print(f"✅ LLMService initialized with Groq: {settings.LLM_MODEL}")
            else:  # gemini
                self.llm = ChatGoogleGenerativeAI(
                    model="gemini-pro",
                    temperature=0.7,
                    google_api_key=settings.GEMINI_API_KEY,
                    max_retries=2,
                    request_timeout=30
                )
                print(f"✅ LLMService initialized with Gemini Pro")
        except Exception as e:
            print(f"❌ Error initializing LLMService: {str(e)}")
            raise
    
    async def generate_response(
        self, 
        user_input: str, 
        history: list,
        situation: str,
        mode: str = "llm_only",
        retrieved_context: str = ""
    ) -> Dict:
        """
        Generate response with structured feedback for learners
        Returns: {
            "reply": str,           # Natural conversation response
            "feedback": {            # Structured learning feedback
                "grammar": str,
                "pronunciation": str,
                "suggestion": str
            },
            "processing_time_ms": float
        }
        """
        start_time = time.time()
        
        try:
            # Format history - chỉ lấy 5 messages gần nhất
            history_text = self._format_history(history)
            
            # Build prompt with teacher role
            messages = self._build_prompt(
                user_input=user_input,
                history=history_text,
                situation=situation,
                mode=mode,
                retrieved_context=retrieved_context
            )
            
            # Gọi LLM
            response = await self.llm.ainvoke(messages)
            processing_time = (time.time() - start_time) * 1000  # ms
            
            # Parse structured response
            result = self._parse_structured_response(response.content)
            
            # Add processing time
            result["processing_time_ms"] = round(processing_time, 2)
            
            return result
            
        except Exception as e:
            print(f"❌ Error generating response: {str(e)}")
            return self._get_fallback_response()
    
    def _format_history(self, history: list) -> str:
        """Format conversation history for prompt"""
        if not history:
            return "No previous conversation."
        
        formatted = []
        for msg in history[-5:]:  # Only last 5 exchanges
            if isinstance(msg, dict):
                user = msg.get('user_input', msg.get('user', ''))
                bot = msg.get('bot_response', msg.get('bot', ''))
                if user:
                    formatted.append(f"Student: {user}")
                if bot:
                    formatted.append(f"Teacher: {bot}")
        
        return "\n".join(formatted) if formatted else "No previous conversation."
    
    def _build_prompt(self, user_input: str, history: str, situation: str, 
                     mode: str, retrieved_context: str) -> list:
        """Build prompt với teacher role và few-shot examples"""
        
        system_message = SystemMessage(content=TEACHER_SYSTEM_PROMPT)
        
        # Xây dựng prompt dựa trên mode
        if mode == "llm_only":
            prompt_content = LLM_ONLY_PROMPT.format(
                situation=situation,
                history=history,
                user_input=user_input
            )
        else:  # llm_rag
            prompt_content = LLM_RAG_PROMPT.format(
                situation=situation,
                retrieved_context=retrieved_context,
                history=history,
                user_input=user_input
            )
        
        # Thêm few-shot examples
        full_prompt = f"{FEW_SHOT_EXAMPLES}\n\nNow handle this conversation:\n{prompt_content}"
        
        return [system_message, HumanMessage(content=full_prompt)]
    
    def _parse_structured_response(self, raw_response: str) -> Dict:
        """
        Parse response theo cấu trúc:
        RESPONSE: ...
        GRAMMAR: ...
        PRONUNCIATION: ...
        SUGGESTION: ...
        """
        lines = raw_response.strip().split('\n')
        
        result = {
            "reply": "",
            "feedback": {
                "grammar": "",
                "pronunciation": "",
                "suggestion": ""
            }
        }
        
        current_section = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith("RESPONSE:"):
                result["reply"] = line.replace("RESPONSE:", "").strip()
                current_section = "reply"
            elif line.startswith("GRAMMAR:"):
                result["feedback"]["grammar"] = line.replace("GRAMMAR:", "").strip()
                current_section = "grammar"
            elif line.startswith("PRONUNCIATION:"):
                result["feedback"]["pronunciation"] = line.replace("PRONUNCIATION:", "").strip()
                current_section = "pronunciation"
            elif line.startswith("SUGGESTION:"):
                result["feedback"]["suggestion"] = line.replace("SUGGESTION:", "").strip()
                current_section = "suggestion"
            elif current_section:  # Multi-line content
                if current_section == "reply":
                    result["reply"] += " " + line
                elif current_section == "grammar":
                    result["feedback"]["grammar"] += " " + line
                elif current_section == "pronunciation":
                    result["feedback"]["pronunciation"] += " " + line
                elif current_section == "suggestion":
                    result["feedback"]["suggestion"] += " " + line
        
        # Validate và fill missing fields
        if not result["reply"]:
            result["reply"] = "I understand. Could you tell me more?"
        
        for field in ["grammar", "pronunciation", "suggestion"]:
            if not result["feedback"][field]:
                result["feedback"][field] = "Good job! Keep practicing."
        
        return result
    
    def _get_fallback_response(self) -> Dict:
        """Fallback response khi có lỗi"""
        return {
            "reply": "I'm having trouble understanding. Could you please repeat that?",
            "feedback": {
                "grammar": "System error. Please try again.",
                "pronunciation": "Please speak clearly.",
                "suggestion": "Try again with a simpler sentence."
            },
            "processing_time_ms": 0
        }
    
    async def generate_feedback_only(self, user_input: str, expected_response: str) -> Dict:
        """
        Generate chỉ feedback (dùng cho pronunciation evaluation)
        """
        prompt = f"""As an English teacher, analyze this student's response:

Expected: {expected_response}
Student said: {user_input}

Provide feedback on:
1. Grammar mistakes (if any)
2. Pronunciation tips (words they might have mispronounced)
3. A corrected version

Format:
GRAMMAR: [feedback]
PRONUNCIATION: [tips]
SUGGESTION: [corrected version]
"""
        try:
            messages = [SystemMessage(content="You are an English teacher."),
                       HumanMessage(content=prompt)]
            response = await self.llm.ainvoke(messages)
            return self._parse_structured_response(response.content)["feedback"]
        except:
            return {
                "grammar": "Could not analyze grammar.",
                "pronunciation": "Keep practicing.",
                "suggestion": expected_response
            }