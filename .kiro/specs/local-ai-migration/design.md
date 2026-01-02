# Design Document: Local AI Migration

## Overview

MindBridge 상담 AI 시스템을 OpenAI API 기반에서 로컬 AI 모델 기반으로 마이그레이션하는 설계입니다. 이 설계는 비용 절감, 데이터 프라이버시 향상, 오프라인 사용 가능성을 확보하면서도 기존 시스템의 품질과 호환성을 유지하는 것을 목표로 합니다.

핵심 접근 방식은 **어댑터 패턴**을 사용하여 기존 LangChain 인터페이스를 유지하면서 백엔드를 로컬 AI 모델로 교체하는 것입니다. 이를 통해 기존 코드의 수정을 최소화하고 점진적 마이그레이션을 지원합니다.

## Architecture

### 전체 아키텍처

```mermaid
graph TB
    subgraph "Application Layer"
        A[MindBridgeCounselor]
        B[EmotionClassifier]
        C[RAG System]
    end
    
    subgraph "Abstraction Layer"
        D[LocalAIAdapter]
        E[ModelManager]
        F[ConfigManager]
    end
    
    subgraph "Local AI Layer"
        G[Ollama Service]
        H[HuggingFace Embeddings]
        I[Model Pool]
    end
    
    subgraph "Fallback Layer"
        J[OpenAI API]
        K[Hybrid Router]
    end
    
    A --> D
    B --> D
    C --> H
    D --> E
    E --> F
    E --> G
    E --> I
    D --> K
    K --> J
    K --> G
```

### 컴포넌트 계층 구조

1. **Application Layer**: 기존 상담 AI 로직 (수정 최소화)
2. **Abstraction Layer**: 로컬 AI와 기존 시스템 간 어댑터
3. **Local AI Layer**: 실제 로컬 AI 모델 실행 환경
4. **Fallback Layer**: 하이브리드 운영 및 폴백 지원

## Components and Interfaces

### 1. LocalAIAdapter

기존 `ChatOpenAI` 인터페이스를 구현하여 완전한 호환성을 제공합니다.

```python
class LocalAIAdapter:
    """OpenAI API 호환 로컬 AI 어댑터"""
    
    def __init__(self, model_name: str = "auto", **kwargs):
        self.model_manager = ModelManager()
        self.config = ConfigManager()
        self.fallback_enabled = kwargs.get('fallback', True)
    
    def invoke(self, messages: List[BaseMessage]) -> AIMessage:
        """메시지 처리 - OpenAI API와 동일한 인터페이스"""
        pass
    
    def stream(self, messages: List[BaseMessage]) -> Iterator[AIMessage]:
        """스트리밍 응답 - OpenAI API와 동일한 인터페이스"""
        pass
```

### 2. ModelManager

로컬 AI 모델의 생명주기를 관리합니다.

```python
class ModelManager:
    """로컬 AI 모델 관리자"""
    
    def __init__(self):
        self.active_models = {}
        self.model_pool = ModelPool()
        self.resource_monitor = ResourceMonitor()
    
    def load_model(self, model_name: str) -> LocalModel:
        """모델 로딩 및 캐싱"""
        pass
    
    def get_best_model(self, task_type: str) -> LocalModel:
        """작업 유형에 따른 최적 모델 선택"""
        pass
    
    def health_check(self) -> Dict[str, bool]:
        """모델 상태 확인"""
        pass
```

### 3. OllamaService

Ollama를 통한 로컬 LLM 실행을 담당합니다.

```python
class OllamaService:
    """Ollama 로컬 LLM 서비스"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.client = ollama.Client(host=base_url)
        self.available_models = []
    
    def generate(self, model: str, prompt: str, **kwargs) -> str:
        """텍스트 생성"""
        pass
    
    def chat(self, model: str, messages: List[Dict], **kwargs) -> str:
        """채팅 형식 대화"""
        pass
    
    def list_models(self) -> List[str]:
        """사용 가능한 모델 목록"""
        pass
```

### 4. ConfigManager

시스템 설정 및 모델 선택 로직을 관리합니다.

```python
class ConfigManager:
    """설정 관리자"""
    
    def __init__(self, config_path: str = "config/local_ai.yaml"):
        self.config_path = config_path
        self.config = self.load_config()
    
    def get_model_config(self, model_name: str) -> Dict:
        """모델별 설정 반환"""
        pass
    
    def get_fallback_config(self) -> Dict:
        """폴백 설정 반환"""
        pass
    
    def update_config(self, updates: Dict) -> None:
        """설정 업데이트"""
        pass
```

### 5. HybridRouter

로컬 AI와 OpenAI API 간 라우팅을 담당합니다.

```python
class HybridRouter:
    """하이브리드 라우팅 관리자"""
    
    def __init__(self):
        self.local_ai = LocalAIAdapter()
        self.openai_client = ChatOpenAI()
        self.routing_strategy = "local_first"
    
    def route_request(self, messages: List[BaseMessage]) -> AIMessage:
        """요청 라우팅 결정"""
        pass
    
    def should_fallback(self, error: Exception) -> bool:
        """폴백 여부 결정"""
        pass
```

## Data Models

### 1. ModelConfig

```python
@dataclass
class ModelConfig:
    """모델 설정 데이터 클래스"""
    name: str
    type: str  # "ollama", "huggingface", "ggml"
    path: str
    parameters: Dict[str, Any]
    resource_requirements: ResourceRequirements
    korean_optimized: bool = False
    
@dataclass
class ResourceRequirements:
    """리소스 요구사항"""
    min_ram_gb: float
    min_vram_gb: float = 0
    cpu_cores: int = 2
    gpu_required: bool = False
```

### 2. ModelResponse

```python
@dataclass
class ModelResponse:
    """모델 응답 데이터 클래스"""
    content: str
    model_name: str
    processing_time: float
    token_count: int
    confidence_score: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
```

### 3. SystemStatus

```python
@dataclass
class SystemStatus:
    """시스템 상태 정보"""
    available_models: List[str]
    active_models: List[str]
    resource_usage: ResourceUsage
    last_health_check: datetime
    errors: List[str] = field(default_factory=list)

@dataclass
class ResourceUsage:
    """리소스 사용량"""
    cpu_percent: float
    memory_percent: float
    gpu_memory_percent: float = 0.0
    disk_usage_gb: float = 0.0
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Local Model Detection and Initialization
*For any* system startup, all available local models should be successfully detected and initialized without external dependencies.
**Validates: Requirements 1.1**

### Property 2: Local-Only Processing
*For any* user input or counseling request, the system should process it entirely using local models without making external API calls.
**Validates: Requirements 1.2, 7.1, 7.3**

### Property 3: Graceful Error Handling
*For any* local model failure or unavailability, the system should return appropriate error messages and attempt fallback strategies.
**Validates: Requirements 1.3, 6.1, 6.2**

### Property 4: Model Priority Selection
*For any* environment where multiple models are available, the system should select models according to configured priority rules (e.g., Ollama first, Korean-optimized models preferred).
**Validates: Requirements 1.4, 3.4, 11.1**

### Property 5: Local Embedding Generation
*For any* text input, the embedding service should generate vectors using local HuggingFace models without external API calls.
**Validates: Requirements 2.1, 2.2, 2.3**

### Property 6: Dynamic Configuration Management
*For any* configuration change, the system should apply new settings without requiring restart and route requests to newly configured models.
**Validates: Requirements 3.1, 3.2, 3.3**

### Property 7: Resource Optimization
*For any* system operation, resource usage should be monitored and optimized, with automatic fallback to lighter models when resources are constrained.
**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 8.1, 8.2**

### Property 8: Interface Compatibility
*For any* existing code using ChatOpenAI interface, the local AI adapter should provide identical methods and response formats without requiring code modifications.
**Validates: Requirements 5.1, 5.2, 5.3, 5.4**

### Property 9: Comprehensive Error Recovery
*For any* model failure scenario, the system should implement retry logic, attempt alternative models, and provide clear error messages with resolution guidance.
**Validates: Requirements 6.3, 6.4**

### Property 10: Data Privacy Assurance
*For any* user data or system operation, all processing should occur locally with no external network connections when privacy mode is enabled.
**Validates: Requirements 7.2, 7.4**

### Property 11: GPU Acceleration Utilization
*For any* system with available GPU resources, the local AI system should automatically detect and utilize GPU acceleration for improved performance.
**Validates: Requirements 8.3**

### Property 12: Concurrent Request Handling
*For any* multi-user environment, the system should efficiently handle simultaneous requests without degrading performance or causing conflicts.
**Validates: Requirements 8.4**

### Property 13: Quality Assessment and Monitoring
*For any* generated response, the system should automatically evaluate quality and trigger warnings when responses fall below configured thresholds.
**Validates: Requirements 9.1, 9.2, 9.3, 9.4**

### Property 14: Automated Installation and Setup
*For any* fresh installation, the system should automatically install required tools, download recommended models, and verify system compatibility.
**Validates: Requirements 10.1, 10.2, 10.3**

### Property 15: Container Deployment Support
*For any* Docker environment, the system should support containerized deployment with all dependencies properly configured.
**Validates: Requirements 10.4**

### Property 16: Korean Language Optimization
*For any* Korean text input, the system should prioritize Korean-optimized models and generate culturally appropriate responses, with fallback to multilingual models when needed.
**Validates: Requirements 11.2, 11.3, 11.4**

### Property 17: Hybrid Operation Mode
*For any* hybrid configuration, the system should support simultaneous OpenAI API and local AI operation, with configurable traffic routing and automatic fallback capabilities.
**Validates: Requirements 12.1, 12.2, 12.3, 12.4**

## Error Handling

### 1. Model Loading Failures

**Scenario**: 로컬 모델 로딩 실패
- **Detection**: 모델 초기화 시 예외 발생 모니터링
- **Response**: 대체 모델 시도 → 경량 모델 시도 → 오류 메시지 반환
- **Recovery**: 백그라운드에서 주기적 재시도

### 2. Resource Exhaustion

**Scenario**: 메모리/CPU 리소스 부족
- **Detection**: 실시간 리소스 모니터링 (임계값: 메모리 85%, CPU 90%)
- **Response**: 자동 경량 모델 전환 → 요청 큐잉 → 사용자 알림
- **Recovery**: 리소스 해제 후 원래 모델로 복귀

### 3. Network Isolation Failures

**Scenario**: 외부 API 호출 시도 감지
- **Detection**: 네트워크 트래픽 모니터링
- **Response**: 연결 차단 → 로컬 처리 강제 → 보안 로그 기록
- **Recovery**: 설정 검토 및 수정

### 4. Configuration Errors

**Scenario**: 잘못된 설정 파일
- **Detection**: 설정 파일 유효성 검사
- **Response**: 기본값 사용 → 오류 상세 로깅 → 사용자 가이드 제공
- **Recovery**: 설정 파일 자동 복구 또는 재생성

### 5. Model Quality Degradation

**Scenario**: 응답 품질 저하 감지
- **Detection**: 자동 품질 평가 시스템
- **Response**: 대체 모델 시도 → 품질 임계값 조정 → 관리자 알림
- **Recovery**: 모델 재학습 또는 업데이트 권장

## Testing Strategy

### Dual Testing Approach

이 시스템은 **단위 테스트**와 **속성 기반 테스트(Property-Based Testing)**를 모두 활용하여 포괄적인 검증을 수행합니다.

#### Unit Testing Focus Areas

- **특정 예시 검증**: 알려진 입력에 대한 예상 출력 확인
- **경계값 테스트**: 리소스 한계, 설정 범위 등의 경계 조건
- **통합 지점**: 컴포넌트 간 인터페이스 동작 확인
- **오류 조건**: 특정 실패 시나리오에 대한 적절한 처리

#### Property-Based Testing Configuration

- **테스트 라이브러리**: Python `hypothesis` 사용
- **최소 반복 횟수**: 각 속성당 100회 이상
- **태그 형식**: `Feature: local-ai-migration, Property {number}: {property_text}`

#### Property Test Examples

```python
# Property 2: Local-Only Processing
@given(user_input=text(min_size=1, max_size=1000))
def test_local_only_processing(user_input):
    """Feature: local-ai-migration, Property 2: Local-Only Processing"""
    with network_monitor() as monitor:
        response = local_ai_adapter.invoke([HumanMessage(content=user_input)])
        assert monitor.external_calls == 0
        assert response is not None

# Property 7: Resource Optimization  
@given(concurrent_requests=integers(min_value=1, max_value=50))
def test_resource_optimization(concurrent_requests):
    """Feature: local-ai-migration, Property 7: Resource Optimization"""
    initial_memory = get_memory_usage()
    responses = process_concurrent_requests(concurrent_requests)
    final_memory = get_memory_usage()
    
    assert all(r is not None for r in responses)
    assert final_memory < initial_memory * 1.5  # Memory growth limit
```

### Integration Testing

- **End-to-End Workflows**: 전체 상담 세션 시뮬레이션
- **Performance Benchmarks**: OpenAI API 대비 응답 시간 및 품질 비교
- **Stress Testing**: 높은 부하 상황에서의 시스템 안정성
- **Compatibility Testing**: 기존 MindBridge 컴포넌트와의 호환성

### Quality Assurance

#### Automated Quality Metrics

1. **Response Relevance**: 상담 맥락과의 관련성 점수
2. **Korean Language Quality**: 한국어 문법 및 자연스러움 평가
3. **Emotional Appropriateness**: 감정 상황에 맞는 응답 적절성
4. **Safety Compliance**: 안전 가이드라인 준수 여부

#### A/B Testing Framework

```python
class QualityComparator:
    """OpenAI vs Local AI 품질 비교"""
    
    def compare_responses(self, test_cases: List[str]) -> ComparisonReport:
        """동일 입력에 대한 OpenAI와 로컬 AI 응답 비교"""
        pass
    
    def generate_quality_report(self) -> QualityReport:
        """품질 메트릭 종합 리포트 생성"""
        pass
```

### Deployment Testing

- **Docker Container**: 컨테이너화된 환경에서의 동작 검증
- **Resource Constraints**: 제한된 하드웨어에서의 성능 테스트
- **Network Isolation**: 완전 오프라인 환경에서의 동작 확인
- **Migration Scenarios**: 점진적 마이그레이션 과정 시뮬레이션

이 테스트 전략을 통해 로컬 AI 마이그레이션의 안정성, 성능, 품질을 종합적으로 보장합니다.