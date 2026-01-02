from typing import Dict
from langchain_openai import ChatOpenAI

class EmotionClassifier:
    """사용자 발화에서 감정을 자동으로 분류"""

    def __init__(self, model_name: str = "gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        
    def classify(self, user_input: str) -> Dict:
        """사용자 발화 분류"""
        
        prompt = f"""당신은 감정 분석 전문가입니다.

사용자의 발화: "{user_input}"

다음 형식으로 응답하세요:
PRIMARY_EMOTION: [행복/슬픔/분노/두려움/혐오/놀람/중립 중 하나]
SPECIFIC_EMOTIONS: [관련된 감정들, 쉼표로 구분]
VALENCE: [-1.0 ~ 1.0 사이의 숫자]
AROUSAL: [0.0 ~ 1.0 사이의 숫자]

예시:
발화: "문자 답장이 며칠째 없어"
PRIMARY_EMOTION: 두려움
SPECIFIC_EMOTIONS: 불안, 외로움
VALENCE: -0.6
AROUSAL: 0.7

이제 분석해주세요:"""
        
        response = self.llm.invoke(prompt)
        
        result = {
            "user_input": user_input,
            "primary_emotion": self._parse_field(response.content, "PRIMARY_EMOTION"),
            "specific_emotions": self._parse_field(response.content, "SPECIFIC_EMOTIONS"),
            "valence": self._parse_float(response.content, "VALENCE"),
            "arousal": self._parse_float(response.content, "AROUSAL"),
            "raw_response": response.content
        }
        
        return result
    
    def _parse_field(self, text: str, field_name: str) -> str:
        for line in text.split('\n'):
            if field_name in line:
                return line.split(':')[1].strip()
        return ""
    
    def _parse_float(self, text: str, field_name: str) -> float:
        for line in text.split('\n'):
            if field_name in line:
                try:
                    return float(line.split(':')[1].strip())
                except:
                    return 0.0
        return 0.0
