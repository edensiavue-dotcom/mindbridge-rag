from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from pathlib import Path
import json

class MindBridgeRAG:
    """MindBridge RAG 시스템"""
    
    def __init__(self, knowledge_base_dir: str = "knowledge_base"):
        self.kb_dir = Path(knowledge_base_dir)
        
        print("📦 임베딩 모델 로드 중...")
        self.embeddings = HuggingFaceEmbeddings(
model_name="sentence-transformers/all-MiniLM-L6-v2"        )
        
        self.vectorstore = None
        self.retriever = None
    
    def load_knowledge_base(self):
        """마크다운 + JSON 파일 로드"""
        
        documents = []
        
        # 1. emotion_system.md 로드
        md_file = self.kb_dir / "emotion_system.md"
        if md_file.exists():
            print(f"📄 {md_file.name} 로드 중...")
            content = md_file.read_text(encoding='utf-8')
            
            sections = content.split('\n## ')
            for section in sections:
                if section.strip():
                    doc = Document(
                        page_content=section[:500],
                        metadata={"source": "emotion_system.md"}
                    )
                    documents.append(doc)
        
        # 2. example_conversations.json 로드
        json_file = self.kb_dir / "example_conversations.json"
        if json_file.exists():
            print(f"📄 {json_file.name} 로드 중...")
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for conv in data.get('conversations', []):
                doc = Document(
                    page_content=f"{conv['scenario']}\n{conv['user_input']}\n{conv['counselor_response']}",
                    metadata={"source": "example_conversations.json"}
                )
                documents.append(doc)
        
        # 3. safety_guidelines.md 로드
        safety_file = self.kb_dir / "safety_guidelines.md"
        if safety_file.exists():
            print(f"📄 {safety_file.name} 로드 중...")
            content = safety_file.read_text(encoding='utf-8')
            doc = Document(
                page_content=content,
                metadata={"source": "safety_guidelines.md"}
            )
            documents.append(doc)
        
        print(f"✅ 총 {len(documents)}개 문서 로드 완료")
        
        print("🔍 벡터 임베딩 중...")
        self.vectorstore = FAISS.from_documents(documents, self.embeddings)
        
        self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})
        
        print("✅ RAG 시스템 준비 완료!")
    
    def retrieve(self, query: str) -> list:
        """쿼리와 관련된 문서 검색"""
        if not self.retriever:
            raise ValueError("RAG 시스템이 초기화되지 않았습니다.")
        
        results = self.retriever.invoke(query)
        return results
    
    def save_vectorstore(self, path: str = "vectorstore"):
        """벡터스토어 저장"""
        if self.vectorstore:
            self.vectorstore.save_local(path)
            print(f"💾 저장됨: {path}/")
    
    def load_vectorstore(self, path: str = "vectorstore"):
        """벡터스토어 로드"""
        self.vectorstore = FAISS.load_local(path, self.embeddings, allow_dangerous_deserialization=True)
        self.retriever = self.vectorstore.as_retriever(search_kwargs={"k": 3})
        print("⚡ 벡터스토어 로드 완료!")
