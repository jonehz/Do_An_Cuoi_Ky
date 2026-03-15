import openai
from app.core.config import settings

class STTService:
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
    
    async def transcribe(self, audio_file) -> str:
        """Convert speech to text using Whisper API"""
        try:
            response = openai.Audio.transcribe(
                model=settings.WHISPER_MODEL,
                file=audio_file,
                language="en"
            )
            return response.text
        except Exception as e:
            raise Exception(f"STT failed: {str(e)}")
    
    async def evaluate_pronunciation(
        self, 
        transcribed_text: str, 
        expected_text: str
    ) -> dict:
        """Đánh giá phát âm cơ bản bằng text comparison"""
        from difflib import SequenceMatcher
        import Levenshtein
        
        # Tính WER (Word Error Rate) đơn giản
        transcribed_words = transcribed_text.lower().split()
        expected_words = expected_text.lower().split()
        
        # Levenshtein distance để tìm từ sai
        wrong_words = []
        for tw, ew in zip(transcribed_words, expected_words):
            if tw != ew and Levenshtein.ratio(tw, ew) < 0.8:
                wrong_words.append({
                    "user_said": tw,
                    "expected": ew,
                    "similarity": Levenshtein.ratio(tw, ew)
                })
        
        # Tính accuracy
        wer = Levenshtein.distance(
            ' '.join(transcribed_words), 
            ' '.join(expected_words)
        ) / len(expected_words)
        
        return {
            "accuracy_score": 1 - min(wer, 1.0),
            "wrong_words": wrong_words,
            "overall_feedback": self._generate_feedback(wer, wrong_words)
        }
    
    def _generate_feedback(self, wer: float, wrong_words: list) -> str:
        if wer < 0.2:
            return "Excellent pronunciation!"
        elif wer < 0.4:
            return "Good, but try to speak more clearly."
        else:
            return "Some words are hard to understand. Practice these words: " + ", ".join([w['expected'] for w in wrong_words])