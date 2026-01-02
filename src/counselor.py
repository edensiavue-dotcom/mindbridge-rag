import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from dotenv import load_dotenv  
import os
load_dotenv() 
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from emotion_classifier import EmotionClassifier
from rag_system import MindBridgeRAG
from dotenv import load_dotenv
import os

# .env 파일 로드
load_dotenv()

class MindBridgeCounselor:
    """MindBridge 상담 AI"""
    
    def __init__(self):
        print("🚀 MindBridge 초기화 중...")
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0.7)
        self.classifier = EmotionClassifier()
        self.rag = MindBridgeRAG()
        
        try:
            self.rag.load_vectorstore()
            print("⚡ 벡터스토어 로드됨")
        except:
            print("📚 새로운 지식 베이스 학습 중...")
            self.rag.load_knowledge_base()
            self.rag.save_vectorstore()
        
        self.system_message = """당신은 MindBridge라는 관계 심리 상담 AI입니다.

- 연애/관계 고민을 듣고, 사용자가 감정을 이해하도록 돕기
- 공감과 질문으로 스스로 깨닫도록 유도
- 작은 행동 실험을 제안하되, 한 가지만 제시

응답 구조:
1. 공감 (상황/감정을 반복하며 인정)
2. 정리 (지금까지의 흐름 요약)
3. 감정 탐색 (구체적 감정 2~3개 선택지)
4. 작은 제안 (한 가지 행동/생각의 변화)

언어: 존댓말, 구체적, 전문용어 피하기"""
    
    def consult(self, user_input: str) -> dict:
        """상담 응답 생성"""
        
        print("\n[1] 감정 분류...")
        emotion_result = self.classifier.classify(user_input)
        print(f"감정: {emotion_result['primary_emotion']}")
        
        print("[2] 안전 확인...")
        if self._check_risk(user_input):
            return {"response": self._get_risk_response(), "is_risk": True}
        
        print("[3] 관련 사례 검색...")
        context_docs = self.rag.retrieve(user_input)
        context = "\n".join([doc.page_content for doc in context_docs])
        
        print("[4] 상담 응답 생성...")
        prompt = f"""참고자료:
{context}

사용자: {user_input}

감정: {emotion_result['primary_emotion']}
세부: {emotion_result['specific_emotions']}

4단 구조로 응답하세요."""
        
        messages = [
            SystemMessage(content=self.system_message),
            HumanMessage(content=prompt)
        ]
        
        response = self.llm.invoke(messages)
        
        return {"response": response.content, "is_risk": False}
    
    def _check_risk(self, text: str) -> bool:
        """자살/자해 키워드 감지"""
        risk_keywords = ["죽고 싶", "자살", "자해", "끝내고"]
        return any(keyword in text for keyword in risk_keywords)
    
    def _get_risk_response(self) -> str:
        return """힘드신 마음이 정말 크시군요.

**긴급 연락처:**
- 정신건강위기상담전화: 1393
- 생명의전화: 1597-0156

지금 바로 전화해주세요."""
