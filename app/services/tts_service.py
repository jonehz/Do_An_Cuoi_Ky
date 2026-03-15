import edge_tts
import asyncio
import base64

class TTSService:
    def __init__(self):
        # Dùng giọng Mỹ tự nhiên
        self.voice = "en-US-JennyNeural"  # Edge-TTS voice
        
    async def synthesize(self, text: str) -> str:
        """Convert text to speech, return base64 audio"""
        try:
            communicate = edge_tts.Communicate(text, self.voice)
            
            # Lưu audio vào bytes
            audio_bytes = b""
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_bytes += chunk["data"]
            
            # Encode base64 để gửi qua API
            audio_base64 = base64.b64encode(audio_bytes).decode('utf-8')
            return audio_base64
            
        except Exception as e:
            raise Exception(f"TTS failed: {str(e)}")