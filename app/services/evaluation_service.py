from typing import Dict, List, Optional
import Levenshtein
from difflib import SequenceMatcher
import re
from app.models.chat import PronunciationFeedback  # THÊM DÒNG NÀY

class EvaluationService:
    def __init__(self):
        self.common_mistakes = self._load_common_mistakes()
    
    def _load_common_mistakes(self) -> Dict:
        """Load common grammar mistakes database"""
        return {
            "i is": "I am",
            "you is": "you are",
            "he go": "he goes",
            "she go": "she goes",
            # Add more common mistakes
        }
    
    async def evaluate_response(
        self,
        user_input: str,
        expected_context: Optional[str] = None,
        situation: Optional[str] = None
    ) -> Dict:
        """Đánh giá tổng thể câu trả lời"""
        
        # 1. Grammar check
        grammar_feedback = self._check_grammar(user_input)
        
        # 2. Vocabulary check
        vocab_feedback = self._check_vocabulary(user_input, situation)
        
        # 3. Fluency check (dựa trên độ dài và complexity)
        fluency_score = self._check_fluency(user_input)
        
        # 4. So sánh với expected context nếu có
        context_match = 1.0
        if expected_context:
            context_match = self._calculate_context_match(user_input, expected_context)
        
        return {
            "grammar": grammar_feedback,
            "vocabulary": vocab_feedback,
            "fluency_score": fluency_score,
            "context_match": context_match,
            "suggestions": self._generate_suggestions(
                user_input, grammar_feedback, vocab_feedback
            )
        }
    
    def _check_grammar(self, text: str) -> Dict:
        """Kiểm tra lỗi ngữ pháp cơ bản"""
        text_lower = text.lower().strip()
        issues = []
        
        # Check common mistakes
        for mistake, correction in self.common_mistakes.items():
            if mistake in text_lower:
                issues.append({
                    "error": mistake,
                    "suggestion": correction,
                    "type": "common_mistake"
                })
        
        # Check basic grammar rules
        sentences = re.split(r'[.!?]+', text)
        for sentence in sentences:
            if sentence.strip():
                # Check capitalization
                if sentence[0].isalpha() and not sentence[0].isupper():
                    issues.append({
                        "error": "capitalization",
                        "suggestion": "Start sentence with capital letter",
                        "type": "basic"
                    })
                
                # Check subject-verb agreement (simplified)
                words = sentence.strip().split()
                if len(words) >= 2:
                    if words[0].lower() in ["he", "she", "it"] and words[1].endswith("s"):
                        # Check for missing 's' in present tense
                        pass
        
        return {
            "has_issues": len(issues) > 0,
            "issues": issues,
            "overall": f"Found {len(issues)} grammar issues" if issues else "Grammar looks good!"
        }
    
    def _check_vocabulary(self, text: str, situation: Optional[str]) -> Dict:
        """Kiểm tra từ vựng theo tình huống"""
        # Simple vocabulary suggestions based on situation
        situation_vocab = {
            "restaurant": ["delicious", "appetizer", "main course", "dessert", "waiter"],
            "interview": ["experience", "skills", "qualification", "position", "company"],
            "direction": ["straight", "corner", "intersection", "block", "landmark"]
        }
        
        if situation and situation in situation_vocab:
            suggested_words = situation_vocab[situation]
            used_words = [word for word in suggested_words if word in text.lower()]
            missing_words = [word for word in suggested_words if word not in text.lower()]
            
            return {
                "situation_appropriate": len(used_words) > 0,
                "used_vocab": used_words,
                "suggested_vocab": missing_words[:3],  # Suggest top 3 missing words
                "overall": "Good vocabulary!" if len(used_words) >= 2 else "Try using more situation-specific words"
            }
        
        return {"overall": "Vocabulary check completed"}
    
    def _check_fluency(self, text: str) -> float:
        """Đánh giá độ trôi chảy dựa trên độ dài câu"""
        words = text.split()
        if len(words) < 3:
            return 0.5  # Too short
        
        # Average words per sentence
        sentences = re.split(r'[.!?]+', text)
        avg_words_per_sentence = len(words) / len([s for s in sentences if s.strip()])
        
        # Score based on sentence length (optimal: 8-15 words)
        if 8 <= avg_words_per_sentence <= 15:
            return 1.0
        elif avg_words_per_sentence < 5:
            return 0.6
        elif avg_words_per_sentence > 20:
            return 0.7
        else:
            return 0.8
    
    def _calculate_context_match(self, user_input: str, expected: str) -> float:
        """Tính độ tương đồng với context mong đợi"""
        return SequenceMatcher(None, user_input.lower(), expected.lower()).ratio()
    
    def _generate_suggestions(self, user_input: str, grammar_feedback: Dict, vocab_feedback: Dict) -> List[str]:
        """Tạo suggestions tổng hợp"""
        suggestions = []
        
        # Grammar suggestions
        if grammar_feedback.get("has_issues"):
            for issue in grammar_feedback["issues"][:2]:  # Top 2 issues
                suggestions.append(f"Try: {issue['suggestion']}")
        
        # Vocabulary suggestions
        if vocab_feedback.get("suggested_vocab"):
            suggestions.append(
                f"Try using: {', '.join(vocab_feedback['suggested_vocab'])}"
            )
        
        # General improvement
        if len(user_input.split()) < 5:
            suggestions.append("Try to expand your answer with more details")
        
        return suggestions[:3]  # Max 3 suggestions
    
    async def compare_with_expected(
        self,
        user_text: str,
        expected_text: str
    ) -> PronunciationFeedback:  # LỖI Ở ĐÂY - cần import
        """So sánh với expected text cho pronunciation feedback"""
        # Words mismatch detection
        user_words = user_text.lower().split()
        expected_words = expected_text.lower().split()
        
        wrong_words = []
        for i, (uw, ew) in enumerate(zip(user_words, expected_words)):
            similarity = Levenshtein.ratio(uw, ew)
            if similarity < 0.8:  # Threshold for wrong pronunciation
                wrong_words.append({
                    "user_said": uw,
                    "expected": ew,
                    "position": i,
                    "similarity": similarity
                })
        
        # Calculate WER
        wer = Levenshtein.distance(
            ' '.join(user_words),
            ' '.join(expected_words)
        ) / max(len(expected_words), 1)
        
        # Generate feedback
        if wer < 0.2:
            overall = "Great pronunciation! Very clear."
        elif wer < 0.4:
            overall = "Good, but some words need practice."
        else:
            overall = "Try to speak more clearly. Focus on these words: " + \
                     ", ".join([w['expected'] for w in wrong_words[:3]])
        
        return PronunciationFeedback(
            accuracy_score=1 - min(wer, 1.0),
            wrong_words=wrong_words,
            overall_feedback=overall
        )