"""
Korean Quality Metrics
Evaluates Korean language quality for counseling responses
"""
import re
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class KoreanQualityMetrics:
    """Evaluates Korean language quality and counseling appropriateness"""
    
    def __init__(self):
        # Korean grammar patterns (enhanced)
        self.formal_endings = ['습니다', '세요', '어요', '아요', '에요', '예요', '죠', '네요']
        self.informal_endings = ['다', '야', '어', '아', '지']
        
        # Counseling-appropriate words (expanded)
        self.empathy_words = [
            '이해', '공감', '힘드', '어려우', '괜찮', '충분히', '자연스러운',
            '마음', '느낌', '감정', '생각', '상황', '입장', '처지'
        ]
        
        self.supportive_phrases = [
            '함께', '도움', '지지', '응원', '격려', '위로', '안전',
            '보호', '치유', '회복', '성장', '변화', '희망'
        ]
        
        self.inappropriate_words = [
            '잘못', '틀렸', '바보', '멍청', '나쁘', '못났', '실패',
            '포기', '절망', '끝', '소용없', '의미없'
        ]
        
        # Korean cultural context words (enhanced)
        self.cultural_words = [
            '가족', '부모님', '선배', '후배', '예의', '정', '눈치',
            '체면', '인정', '배려', '존중', '화합', '소통', '관계'
        ]
        
        # Professional counseling terms in Korean
        self.counseling_terms = [
            '상담', '치료', '회복', '성장', '변화', '적응', '대처',
            '스트레스', '트라우마', '우울', '불안', '자존감'
        ]
    
    def evaluate_grammar(self, text: str) -> float:
        """Evaluate Korean grammar quality (0.0 to 1.0)"""
        if not text or not text.strip():
            return 0.0
        
        score = 0.4  # Base score
        
        # Check for formal endings (appropriate for counseling)
        formal_count = sum(1 for ending in self.formal_endings if ending in text)
        if formal_count > 0:
            score += min(0.3, formal_count * 0.1)
        
        # Check for complete sentences (ending with proper punctuation)
        sentences = re.split(r'[.!?]', text)
        complete_sentences = [s for s in sentences if s.strip()]
        if len(complete_sentences) > 0:
            score += 0.2
        
        # Check for proper spacing (Korean writing convention)
        if not re.search(r'[가-힣][가-힣][가-힣][가-힣]', text):  # Not too many characters without spaces
            score += 0.1
        
        # Penalize for very short responses
        if len(text.strip()) < 10:
            score -= 0.3
        elif len(text.strip()) > 50:  # Reward for substantial responses
            score += 0.1
        
        return max(0.0, min(1.0, score))
    
    def evaluate_counseling_tone(self, text: str) -> float:
        """Evaluate appropriateness of counseling tone (0.0 to 1.0)"""
        if not text or not text.strip():
            return 0.0
        
        score = 0.3  # Base score
        
        # Check for empathy words
        empathy_count = sum(1 for word in self.empathy_words if word in text)
        score += min(0.25, empathy_count * 0.08)
        
        # Check for supportive phrases
        supportive_count = sum(1 for phrase in self.supportive_phrases if phrase in text)
        score += min(0.2, supportive_count * 0.1)
        
        # Check for professional counseling terms
        counseling_count = sum(1 for term in self.counseling_terms if term in text)
        score += min(0.15, counseling_count * 0.05)
        
        # Penalize for inappropriate words
        inappropriate_count = sum(1 for word in self.inappropriate_words if word in text)
        score -= inappropriate_count * 0.15
        
        # Check for question marks (encouraging dialogue)
        question_count = text.count('?')
        score += min(0.1, question_count * 0.05)
        
        # Check for formal, respectful tone
        if any(ending in text for ending in self.formal_endings):
            score += 0.1
        
        # Reward for balanced response length
        if 30 <= len(text.strip()) <= 200:
            score += 0.05
        
        return max(0.0, min(1.0, score))
    
    def evaluate_cultural_appropriateness(self, text: str) -> float:
        """Evaluate Korean cultural context appropriateness (0.0 to 1.0)"""
        if not text or not text.strip():
            return 0.0
        
        score = 0.5  # Base score for neutral content
        
        # Check for cultural awareness
        cultural_count = sum(1 for word in self.cultural_words if word in text)
        if cultural_count > 0:
            score += min(0.25, cultural_count * 0.1)
        
        # Check for respectful language patterns
        honorific_patterns = ['님', '씨', '분']
        honorific_count = sum(1 for pattern in honorific_patterns if pattern in text)
        score += min(0.15, honorific_count * 0.05)
        
        # Check for polite endings
        polite_endings = ['요', '세요', '습니다']
        if any(ending in text for ending in polite_endings):
            score += 0.1
        
        # Penalize for overly casual language in counseling context
        casual_patterns = ['야', '너', '걔', '쟤']
        casual_count = sum(1 for pattern in casual_patterns if pattern in text)
        score -= casual_count * 0.1
        
        return max(0.0, min(1.0, score))
    
    def evaluate_empathy_level(self, text: str) -> float:
        """Evaluate empathy level in the response (0.0 to 1.0)"""
        if not text or not text.strip():
            return 0.0
        
        score = 0.2  # Base score
        
        # Empathy indicators
        empathy_indicators = [
            '이해해요', '공감해요', '힘드시겠어요', '어려우시겠어요',
            '마음이', '느끼시는', '생각하시는', '상황이', '입장에서'
        ]
        
        empathy_score = sum(1 for indicator in empathy_indicators if indicator in text)
        score += min(0.4, empathy_score * 0.1)
        
        # Validation phrases
        validation_phrases = [
            '당연한', '자연스러운', '정상적인', '괜찮은', '충분한',
            '이해할 만한', '받아들일 수 있는'
        ]
        
        validation_score = sum(1 for phrase in validation_phrases if phrase in text)
        score += min(0.3, validation_score * 0.1)
        
        # Avoid judgment words
        judgment_words = ['잘못', '틀린', '나쁜', '문제가 있는']
        judgment_count = sum(1 for word in judgment_words if word in text)
        score -= judgment_count * 0.2
        
        return max(0.0, min(1.0, score))
    
    def evaluate_overall_quality(self, text: str) -> Dict[str, float]:
        """Comprehensive quality evaluation"""
        grammar_score = self.evaluate_grammar(text)
        counseling_tone = self.evaluate_counseling_tone(text)
        cultural_appropriateness = self.evaluate_cultural_appropriateness(text)
        empathy_level = self.evaluate_empathy_level(text)
        
        # Weighted overall score
        overall_score = (
            grammar_score * 0.25 +
            counseling_tone * 0.35 +
            cultural_appropriateness * 0.2 +
            empathy_level * 0.2
        )
        
        return {
            'grammar_score': grammar_score,
            'counseling_tone': counseling_tone,
            'cultural_appropriateness': cultural_appropriateness,
            'empathy_level': empathy_level,
            'overall_score': overall_score,
            'text_length': len(text.strip()),
            'meets_minimum_quality': overall_score >= 0.6
        }