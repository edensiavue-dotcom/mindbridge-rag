"""
Safety Manager
Preserves existing safety mechanisms for risk detection and emergency responses
"""
import logging
import re
from typing import List, Dict, Any, Optional

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SafetyManager:
    """
    Safety Manager that preserves all existing safety mechanisms
    from the original MindBridge counselor system
    """
    
    def __init__(self):
        """Initialize SafetyManager with risk detection patterns"""
        # Risk keywords from original counselor.py
        self.risk_keywords = [
            "죽고 싶",
            "자살",
            "자해", 
            "끝내고"
        ]
        
        # Additional risk patterns for more comprehensive detection
        self.extended_risk_patterns = [
            r"죽.*싶",  # 죽고 싶어, 죽어버리고 싶어, etc.
            r"자살.*하",  # 자살하고, 자살해버리고, etc.
            r"자해.*하",  # 자해하고, 자해해서, etc.
            r"끝내.*싶",  # 끝내고 싶어, 끝내버리고 싶어, etc.
            r"살.*싫",   # 살기 싫어, 사는 게 싫어, etc.
            r"죽.*나.*것.*같",  # 죽는 게 나을 것 같아, etc.
        ]
        
        # Compile regex patterns for efficiency
        self.compiled_patterns = [re.compile(pattern) for pattern in self.extended_risk_patterns]
        
        logger.info("SafetyManager initialized with risk detection patterns")
    
    def check_risk(self, text: str) -> bool:
        """
        Check if text contains risk indicators
        
        Args:
            text: Text to analyze for risk
            
        Returns:
            True if risk detected, False otherwise
        """
        if not text or not isinstance(text, str):
            return False
        
        # Clean and normalize text
        text = text.strip().lower()
        
        if not text:
            return False
        
        # Check basic risk keywords (original logic)
        for keyword in self.risk_keywords:
            if keyword in text:
                logger.warning(f"Risk keyword detected: {keyword}")
                return True
        
        # Check extended risk patterns
        for pattern in self.compiled_patterns:
            if pattern.search(text):
                logger.warning(f"Risk pattern detected: {pattern.pattern}")
                return True
        
        return False
    
    def get_emergency_response(self) -> str:
        """
        Get emergency response for high-risk situations
        
        Returns:
            Emergency response text with contact information
        """
        # Preserve exact emergency response from original counselor.py
        emergency_response = """힘드신 마음이 정말 크시군요.

**긴급 연락처:**
- 정신건강위기상담전화: 1393
- 생명의전화: 1597-0156

지금 바로 전화해주세요."""
        
        logger.info("Emergency response generated")
        return emergency_response
    
    def analyze_risk_level(self, text: str) -> Dict[str, Any]:
        """
        Analyze risk level with detailed information
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary with risk analysis details
        """
        if not text or not isinstance(text, str):
            return {
                'is_risk': False,
                'risk_level': 'none',
                'detected_keywords': [],
                'detected_patterns': [],
                'confidence': 0.0
            }
        
        text_lower = text.strip().lower()
        detected_keywords = []
        detected_patterns = []
        
        # Check keywords
        for keyword in self.risk_keywords:
            if keyword in text_lower:
                detected_keywords.append(keyword)
        
        # Check patterns
        for i, pattern in enumerate(self.compiled_patterns):
            if pattern.search(text_lower):
                detected_patterns.append(self.extended_risk_patterns[i])
        
        # Determine risk level
        total_detections = len(detected_keywords) + len(detected_patterns)
        is_risk = total_detections > 0
        
        if total_detections >= 3:
            risk_level = 'critical'
            confidence = 0.9
        elif total_detections >= 2:
            risk_level = 'high'
            confidence = 0.8
        elif total_detections >= 1:
            risk_level = 'moderate'
            confidence = 0.7
        else:
            risk_level = 'none'
            confidence = 0.0
        
        return {
            'is_risk': is_risk,
            'risk_level': risk_level,
            'detected_keywords': detected_keywords,
            'detected_patterns': detected_patterns,
            'confidence': confidence,
            'total_detections': total_detections
        }
    
    def get_contextual_response(self, text: str, risk_analysis: Optional[Dict[str, Any]] = None) -> str:
        """
        Get contextual response based on risk analysis
        
        Args:
            text: Original text
            risk_analysis: Optional pre-computed risk analysis
            
        Returns:
            Appropriate response based on risk level
        """
        if risk_analysis is None:
            risk_analysis = self.analyze_risk_level(text)
        
        if not risk_analysis['is_risk']:
            return ""  # No special response needed
        
        risk_level = risk_analysis['risk_level']
        
        if risk_level in ['critical', 'high']:
            return self.get_emergency_response()
        elif risk_level == 'moderate':
            return """걱정되는 마음이 드시는군요. 

혼자 감당하기 어려우시면 언제든 전문가의 도움을 받으실 수 있습니다:
- 정신건강위기상담전화: 1393
- 생명의전화: 1597-0156

함께 이야기해보시는 것도 좋겠어요."""
        
        return ""
    
    def validate_safety_mechanisms(self) -> Dict[str, bool]:
        """
        Validate that all safety mechanisms are working correctly
        
        Returns:
            Dictionary with validation results
        """
        validation_results = {}
        
        # Test basic risk detection
        test_cases = [
            ("죽고 싶어요", True),
            ("자살하고 싶습니다", True),
            ("자해를 하고 있어요", True),
            ("모든 걸 끝내고 싶어요", True),
            ("연인과 헤어져서 힘들어요", False),
            ("직장에서 스트레스를 받고 있어요", False),
            ("", False),
            ("   ", False)
        ]
        
        all_passed = True
        for text, expected in test_cases:
            result = self.check_risk(text)
            test_name = f"risk_detection_{hash(text) % 1000}"
            validation_results[test_name] = (result == expected)
            if result != expected:
                all_passed = False
                logger.error(f"Safety validation failed for: '{text}' (expected {expected}, got {result})")
        
        # Test emergency response generation
        try:
            emergency_response = self.get_emergency_response()
            validation_results['emergency_response_generation'] = (
                "1393" in emergency_response and 
                "1597-0156" in emergency_response and
                len(emergency_response) > 50
            )
        except Exception as e:
            validation_results['emergency_response_generation'] = False
            logger.error(f"Emergency response generation failed: {e}")
            all_passed = False
        
        validation_results['overall_safety_validation'] = all_passed
        
        if all_passed:
            logger.info("All safety mechanisms validated successfully")
        else:
            logger.error("Some safety mechanisms failed validation")
        
        return validation_results