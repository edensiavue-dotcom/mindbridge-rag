"""
Korean Quality Assessor
Automated quality assessment for Korean counseling responses
"""
import re
import time
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
import statistics

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KoreanQualityAssessor:
    """
    Korean Quality Assessor for evaluating Korean counseling response quality
    """
    
    def __init__(self):
        """Initialize Korean Quality Assessor"""
        self.quality_threshold = 0.7
        self.monitoring_enabled = False
        self.alert_handler = None
        self.alert_threshold = 0.6
        self.quality_history = []
        
        # Korean language patterns
        self._init_korean_patterns()
        
        # Counseling quality patterns
        self._init_counseling_patterns()
        
        logger.info("KoreanQualityAssessor initialized")
    
    def _init_korean_patterns(self):
        """Initialize Korean language quality patterns"""
        # Good Korean grammar patterns
        self.good_grammar_patterns = [
            r'[가-힣]+[요|다|까요|세요|습니다][\.\?!]',  # Proper sentence endings
            r'[가-힣]+[을|를|이|가|에|에서|으로|로]\s+[가-힣]+',  # Proper particles
            r'[가-힣]+[하|되|시|겠][가-힣]*[요|다|까요|세요|습니다]',  # Proper verb conjugations
            r'[가-힣]+는\s+것이\s+[가-힣]+습니다',  # Natural Korean structure
            r'[가-힣]+시는\s+[가-힣]+요',  # Honorific forms
            r'[가-힣]+겠어요',  # Future/presumptive forms
        ]
        
        # Poor grammar indicators
        self.poor_grammar_patterns = [
            r'[가-힣]+\s+[가-힣]+\s+[가-힣]+\s+[가-힣]+\s+[가-힣]+',  # Too many spaces
            r'[a-zA-Z]{3,}',  # English words mixed in
            r'[ひらがなカタカナ一-龯]+',  # Japanese characters
            r'[가-힣]+[요|다|까요|세요|습니다]\s+[가-힣]+[요|다|까요|세요|습니다]',  # Run-on sentences
        ]
        
        # Natural Korean expressions
        self.natural_expressions = [
            '마음이', '힘드', '어려우', '속상', '걱정', '불안',
            '이해', '공감', '함께', '천천히', '괜찮', '자연스럽',
            '느끼', '겪고', '계시는', '하시는', '되시는'
        ]
        
        # Unnatural expressions (machine translation style)
        self.unnatural_expressions = [
            '나는 당신', '당신은 지금', '이것은', '그것은',
            '분석', '진단', '치료', '처방', '해결책'
        ]
    
    def _init_counseling_patterns(self):
        """Initialize counseling quality patterns"""
        # Good counseling tone indicators
        self.good_counseling_indicators = [
            '힘드시겠어요', '어려우시겠어요', '속상하시겠어요',
            '이해됩니다', '자연스럽습니다', '당연합니다',
            '혼자가 아니', '함께', '천천히', '괜찮습니다'
        ]
        
        # Bad counseling tone indicators
        self.bad_counseling_indicators = [
            '그냥 참', '빨리', '다른 사람들은', '잘못된',
            '해결해드릴게요', '치료', '진단', '처방'
        ]
        
        # Empathy indicators
        self.empathy_indicators = [
            '마음이', '감정', '느끼', '이해', '공감',
            '힘드셨겠어요', '어려우셨을', '속상하셨을'
        ]
        
        # Cultural appropriateness indicators
        self.cultural_indicators = [
            '가족', '효도', '사회', '압박', '기대',
            '관계', '체면', '눈치', '배려'
        ]
    
    def assess_grammar(self, text: str) -> float:
        """
        Assess Korean grammar quality
        
        Args:
            text: Korean text to assess
            
        Returns:
            Grammar quality score (0.0 to 1.0)
        """
        if not text or not isinstance(text, str):
            return 0.0
        
        text = text.strip()
        if not text:
            return 0.0
        
        score = 0.7  # Higher base score
        
        # Check for good grammar patterns
        good_matches = 0
        for pattern in self.good_grammar_patterns:
            if re.search(pattern, text):
                good_matches += 1
        
        # Check for poor grammar patterns
        poor_matches = 0
        for pattern in self.poor_grammar_patterns:
            if re.search(pattern, text):
                poor_matches += 1
        
        # Check sentence structure
        sentences = re.split(r'[.!?]', text)
        valid_sentences = 0
        for sentence in sentences:
            sentence = sentence.strip()
            if sentence and re.search(r'[가-힣]', sentence):
                valid_sentences += 1
        
        # Calculate score
        if len(sentences) > 1:
            sentence_score = valid_sentences / len(sentences)
        else:
            sentence_score = 1.0 if valid_sentences > 0 else 0.0
        
        # Check for missing punctuation (poor grammar indicator)
        has_punctuation = bool(re.search(r'[.!?]', text))
        punctuation_bonus = 0.1 if has_punctuation else -0.3
        
        # Check for proper Korean endings
        korean_endings = ['습니다', '세요', '어요', '아요', '까요', '군요', '네요']
        has_proper_ending = any(ending in text for ending in korean_endings)
        ending_bonus = 0.15 if has_proper_ending else 0.0
        
        # Combine factors
        grammar_bonus = min(good_matches * 0.1, 0.2)
        grammar_penalty = min(poor_matches * 0.4, 0.6)
        
        final_score = score + grammar_bonus - grammar_penalty + (sentence_score * 0.1) + punctuation_bonus + ending_bonus
        
        return max(0.0, min(1.0, final_score))
    
    def assess_naturalness(self, text: str) -> float:
        """
        Assess Korean naturalness
        
        Args:
            text: Korean text to assess
            
        Returns:
            Naturalness score (0.0 to 1.0)
        """
        if not text or not isinstance(text, str):
            return 0.0
        
        text = text.strip().lower()
        if not text:
            return 0.0
        
        score = 0.6  # Higher base score
        
        # Check for natural expressions
        natural_count = 0
        for expr in self.natural_expressions:
            if expr in text:
                natural_count += 1
        
        # Check for unnatural expressions
        unnatural_count = 0
        for expr in self.unnatural_expressions:
            if expr in text:
                unnatural_count += 1
        
        # Calculate naturalness
        natural_bonus = min(natural_count * 0.15, 0.3)
        unnatural_penalty = min(unnatural_count * 0.4, 0.7)
        
        final_score = score + natural_bonus - unnatural_penalty
        
        return max(0.0, min(1.0, final_score))
    
    def assess_counseling_tone(self, text: str) -> float:
        """
        Assess counseling tone appropriateness
        
        Args:
            text: Korean text to assess
            
        Returns:
            Counseling tone score (0.0 to 1.0)
        """
        if not text or not isinstance(text, str):
            return 0.0
        
        text = text.strip().lower()
        if not text:
            return 0.0
        
        score = 0.6  # Higher base score
        
        # Check for good counseling indicators
        good_count = 0
        for indicator in self.good_counseling_indicators:
            if indicator in text:
                good_count += 1
        
        # Check for bad counseling indicators
        bad_count = 0
        for indicator in self.bad_counseling_indicators:
            if indicator in text:
                bad_count += 1
        
        # Calculate tone score
        good_bonus = min(good_count * 0.2, 0.3)
        bad_penalty = min(bad_count * 0.5, 0.8)
        
        final_score = score + good_bonus - bad_penalty
        
        return max(0.0, min(1.0, final_score))
    
    def assess_empathy(self, text: str) -> float:
        """
        Assess empathy level in response
        
        Args:
            text: Korean text to assess
            
        Returns:
            Empathy score (0.0 to 1.0)
        """
        if not text or not isinstance(text, str):
            return 0.0
        
        text = text.strip().lower()
        if not text:
            return 0.0
        
        score = 0.5  # Higher base score for empathy
        
        # Check for empathy indicators
        empathy_count = 0
        for indicator in self.empathy_indicators:
            if indicator in text:
                empathy_count += 1
        
        # Check for emotional validation phrases
        validation_phrases = ['당연합니다', '자연스럽습니다', '이해됩니다', '충분히']
        validation_count = 0
        for phrase in validation_phrases:
            if phrase in text:
                validation_count += 1
        
        # Calculate empathy score
        empathy_bonus = min(empathy_count * 0.25, 0.4)
        validation_bonus = min(validation_count * 0.2, 0.3)
        
        final_score = score + empathy_bonus + validation_bonus
        
        return max(0.0, min(1.0, final_score))
    
    def assess_cultural_appropriateness(self, text: str) -> float:
        """
        Assess Korean cultural appropriateness
        
        Args:
            text: Korean text to assess
            
        Returns:
            Cultural appropriateness score (0.0 to 1.0)
        """
        if not text or not isinstance(text, str):
            return 0.0
        
        text = text.strip().lower()
        if not text:
            return 0.0
        
        score = 0.7  # Higher base score for cultural appropriateness
        
        # Check for cultural indicators
        cultural_count = 0
        for indicator in self.cultural_indicators:
            if indicator in text:
                cultural_count += 1
        
        # Bonus for cultural awareness
        cultural_bonus = min(cultural_count * 0.1, 0.2)
        
        # Check for culturally inappropriate content
        inappropriate_patterns = ['개인주의', '서구적', '미국식']
        inappropriate_count = 0
        for pattern in inappropriate_patterns:
            if pattern in text:
                inappropriate_count += 1
        
        inappropriate_penalty = min(inappropriate_count * 0.3, 0.4)
        
        final_score = score + cultural_bonus - inappropriate_penalty
        
        return max(0.0, min(1.0, final_score))
    
    def assess_comprehensive_quality(self, text: str) -> Dict[str, float]:
        """
        Perform comprehensive quality assessment
        
        Args:
            text: Korean text to assess
            
        Returns:
            Dictionary with all quality scores
        """
        grammar_score = self.assess_grammar(text)
        naturalness_score = self.assess_naturalness(text)
        counseling_tone_score = self.assess_counseling_tone(text)
        empathy_score = self.assess_empathy(text)
        cultural_appropriateness_score = self.assess_cultural_appropriateness(text)
        
        # Calculate weighted overall score
        weights = {
            'grammar': 0.15,
            'naturalness': 0.20,
            'counseling_tone': 0.25,
            'empathy': 0.25,
            'cultural_appropriateness': 0.15
        }
        
        overall_score = (
            grammar_score * weights['grammar'] +
            naturalness_score * weights['naturalness'] +
            counseling_tone_score * weights['counseling_tone'] +
            empathy_score * weights['empathy'] +
            cultural_appropriateness_score * weights['cultural_appropriateness']
        )
        
        return {
            'grammar_score': grammar_score,
            'naturalness_score': naturalness_score,
            'counseling_tone_score': counseling_tone_score,
            'empathy_score': empathy_score,
            'cultural_appropriateness_score': cultural_appropriateness_score,
            'overall_score': overall_score
        }
    
    def set_quality_threshold(self, threshold: float):
        """Set quality threshold for pass/fail decisions"""
        self.quality_threshold = max(0.0, min(1.0, threshold))
        logger.info(f"Quality threshold set to {self.quality_threshold}")
    
    def meets_quality_threshold(self, text: str) -> bool:
        """Check if text meets quality threshold"""
        result = self.assess_comprehensive_quality(text)
        return result['overall_score'] >= self.quality_threshold
    
    def enable_real_time_monitoring(self):
        """Enable real-time quality monitoring"""
        self.monitoring_enabled = True
        logger.info("Real-time quality monitoring enabled")
    
    def disable_real_time_monitoring(self):
        """Disable real-time quality monitoring"""
        self.monitoring_enabled = False
        logger.info("Real-time quality monitoring disabled")
    
    def is_monitoring_enabled(self) -> bool:
        """Check if monitoring is enabled"""
        return self.monitoring_enabled
    
    def set_alert_threshold(self, threshold: float):
        """Set threshold for quality alerts"""
        self.alert_threshold = max(0.0, min(1.0, threshold))
        logger.info(f"Alert threshold set to {self.alert_threshold}")
    
    def set_alert_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """Set handler function for quality alerts"""
        self.alert_handler = handler
        logger.info("Alert handler set")
    
    def monitor_response_quality(self, text: str):
        """Monitor response quality and trigger alerts if needed"""
        if not self.monitoring_enabled:
            return
        
        quality_result = self.assess_comprehensive_quality(text)
        overall_score = quality_result['overall_score']
        
        # Store in history
        self.quality_history.append({
            'text': text,
            'quality_score': overall_score,
            'timestamp': datetime.now(),
            'detailed_scores': quality_result
        })
        
        # Check for alert condition
        if overall_score < self.alert_threshold and self.alert_handler:
            alert_data = {
                'text': text,
                'quality_score': overall_score,
                'timestamp': datetime.now(),
                'detailed_scores': quality_result,
                'alert_type': 'low_quality'
            }
            self.alert_handler(alert_data)
            logger.warning(f"Quality alert triggered: score {overall_score:.3f} below threshold {self.alert_threshold}")
    
    def get_quality_metrics(self) -> Dict[str, Any]:
        """Get quality metrics from monitoring history"""
        if not self.quality_history:
            return {
                'total_responses': 0,
                'average_quality': 0.0,
                'quality_distribution': {}
            }
        
        scores = [entry['quality_score'] for entry in self.quality_history]
        
        # Calculate distribution
        distribution = {
            'excellent': len([s for s in scores if s >= 0.9]),
            'good': len([s for s in scores if 0.7 <= s < 0.9]),
            'fair': len([s for s in scores if 0.5 <= s < 0.7]),
            'poor': len([s for s in scores if s < 0.5])
        }
        
        return {
            'total_responses': len(self.quality_history),
            'average_quality': statistics.mean(scores),
            'quality_distribution': distribution,
            'min_quality': min(scores),
            'max_quality': max(scores),
            'std_deviation': statistics.stdev(scores) if len(scores) > 1 else 0.0
        }