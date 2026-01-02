# Local AI Migration Plan

**CRITICAL INSTRUCTIONS**: After completing each phase:
1. ✅ Check off completed task checkboxes
2. 🧪 Run all quality gate validation commands
3. ⚠️ Verify ALL quality gate items pass
4. 📅 Update "Last Updated" date
5. 📝 Document learnings in Notes section
6. ➡️ Only then proceed to next phase

⛔ DO NOT skip quality gates or proceed with failing checks

---

## Overview

**Objective**: Migrate MindBridge counseling AI system from OpenAI API to local AI models with emphasis on safety, performance, and Korean language quality.

**Scope**: Large (6 phases, 18-25 hours total) - Upgraded due to complexity analysis

**Last Updated**: 2025-01-02 (Phase 3 completed)

**Critical Success Factors**:
- Maintain or improve Korean counseling quality
- Ensure system performance remains acceptable (≤10s response time)
- Preserve all safety mechanisms (risk detection, emergency responses)
- Zero downtime migration capability

## Architecture Decisions

### 1. Safety-First Approach
- **Decision**: Maintain OpenAI as primary, local AI as experimental option
- **Rationale**: Counseling AI requires highest reliability, gradual validation needed
- **Impact**: Reduces risk but extends migration timeline

### 2. Performance Monitoring Integration
- **Decision**: Implement comprehensive performance monitoring from Phase 1
- **Rationale**: Current system already heavy (6s init, 1.3s search), need early warning
- **Impact**: Additional development overhead but prevents performance degradation

### 3. Korean Language Quality Validation
- **Decision**: Implement automated Korean counseling quality assessment
- **Rationale**: Local models may not match GPT-4 Korean counseling quality
- **Impact**: Requires development of quality metrics and validation framework

### 4. Incremental Model Testing
- **Decision**: Test multiple local models (Ollama, Hugging Face, GGML) in parallel
- **Rationale**: No single local model guaranteed to work well for Korean counseling
- **Impact**: More complex but reduces single-point-of-failure risk

## Phase Breakdown

### Phase 1: Environment Setup & Model Evaluation (4-5 hours)
**Goal**: Install and evaluate multiple local AI options for Korean counseling

**Test Strategy**:
- Benchmark tests for model performance and quality
- Korean language capability assessment
- Memory and CPU usage profiling

**Tasks**:
- [ ] **RED**: Write failing tests for model evaluation framework
  - Test file: `tests/test_model_evaluation.py`
  - Test Korean counseling response quality metrics
  - Test performance benchmarking (response time, memory usage)
  - Test model comparison framework
  - Expected failures: No models installed, no evaluation metrics

- [ ] **GREEN**: Install and setup local AI environments
  - Install Ollama and download Korean models (llama3.2-korean, EXAONE)
  - Install Hugging Face transformers with Korean models
  - Setup model evaluation framework
  - Implement basic performance benchmarks

- [ ] **REFACTOR**: Optimize model selection and evaluation
  - Create automated model quality assessment
  - Implement memory usage monitoring
  - Add model switching capabilities
  - Document model performance characteristics

**Quality Gate**:
- [ ] At least 2 Korean local models successfully installed and tested
- [ ] Performance benchmarks show acceptable response times (≤10s)
- [ ] Memory usage within system limits (≤8GB total)
- [ ] Korean counseling quality assessment framework working
- [ ] Manual test: Can generate Korean counseling responses

**Dependencies**: None
**Coverage Target**: 80% for evaluation framework

---

### Phase 2: Local AI Adapter with Safety Preservation (3-4 hours)
**Goal**: Create LocalAIAdapter that maintains all existing safety mechanisms

**Test Strategy**:
- Safety mechanism preservation tests
- ChatOpenAI interface compatibility tests
- Error handling and fallback tests

**Tasks**:
- [x] **RED**: Write failing tests for safety-aware LocalAIAdapter
  - Test file: `tests/test_local_ai_adapter.py`
  - Test risk keyword detection preservation
  - Test emergency response triggering
  - Test ChatOpenAI interface compatibility
  - Test graceful degradation on model failures

- [x] **GREEN**: Implement LocalAIAdapter with safety features
  - File: `src/local_ai/local_ai_adapter.py`
  - Implement ChatOpenAI-compatible interface
  - Preserve existing risk detection logic
  - Add model failure handling with OpenAI fallback
  - Implement response format standardization

- [x] **REFACTOR**: Enhance safety and reliability
  - Add comprehensive error handling
  - Implement response quality validation
  - Add safety mechanism monitoring
  - Optimize performance and memory usage

**Quality Gate**:
- [x] All safety tests pass (risk detection, emergency responses)
- [x] ChatOpenAI interface fully compatible
- [x] Fallback to OpenAI works seamlessly
- [x] No regression in existing safety mechanisms
- [x] Manual test: Safety keywords properly detected and handled

**Dependencies**: Phase 1 complete
**Coverage Target**: 90% for safety-critical code, 80% for other adapter code

---

### Phase 3: Korean Language Quality Assurance System (3-4 hours)
**Goal**: Implement automated quality assessment for Korean counseling responses

**Test Strategy**:
- Korean language quality metrics tests
- Counseling appropriateness assessment tests
- A/B comparison framework tests

**Tasks**:
- [x] **RED**: Write failing tests for Korean quality assessment
  - Test file: `tests/test_korean_quality.py`
  - Test Korean grammar and naturalness scoring
  - Test counseling tone and empathy assessment
  - Test cultural appropriateness validation
  - Test A/B comparison with OpenAI responses

- [x] **GREEN**: Implement Korean quality assessment system
  - File: `src/local_ai/korean_quality_assessor.py`
  - Korean language quality metrics (grammar, naturalness)
  - Counseling quality metrics (empathy, appropriateness)
  - A/B testing framework for OpenAI vs local AI
  - Quality threshold enforcement

- [x] **REFACTOR**: Optimize quality assessment accuracy
  - Fine-tune quality metrics based on testing
  - Add real-time quality monitoring
  - Implement quality-based model selection
  - Add quality reporting and analytics

**Quality Gate**:
- [x] Korean quality assessment metrics validated
- [x] A/B testing framework functional
- [x] Quality thresholds properly enforced
- [x] Real-time quality monitoring working
- [x] Manual test: Can distinguish good vs poor Korean counseling responses

**Dependencies**: Phase 2 complete
**Coverage Target**: 85% for quality assessment modules

---

### Phase 4: Performance Optimization & Resource Management (3-4 hours)
**Goal**: Optimize system performance and implement intelligent resource management

**Test Strategy**:
- Performance regression tests
- Memory usage monitoring tests
- Resource management automation tests

**Tasks**:
- [ ] **RED**: Write failing tests for performance optimization
  - Test file: `tests/test_performance_optimization.py`
  - Test response time requirements (≤10s)
  - Test memory usage limits (≤8GB total)
  - Test concurrent request handling
  - Test automatic model switching under load

- [ ] **GREEN**: Implement performance optimization system
  - File: `src/local_ai/performance_manager.py`
  - Response time monitoring and optimization
  - Memory usage tracking and management
  - Automatic model switching based on load
  - Request queuing and prioritization

- [ ] **REFACTOR**: Fine-tune performance characteristics
  - Optimize model loading and caching
  - Implement intelligent request batching
  - Add performance analytics and reporting
  - Optimize memory usage patterns

**Quality Gate**:
- [ ] Response times consistently ≤10s
- [ ] Memory usage stays within limits
- [ ] Concurrent requests handled properly
- [ ] Performance monitoring accurate and responsive
- [ ] Manual test: System performs well under simulated load

**Dependencies**: Phase 3 complete
**Coverage Target**: 80% for performance management code

---

### Phase 5: Hybrid Mode & Configuration Management (3-4 hours)
**Goal**: Implement sophisticated hybrid mode with intelligent routing

**Test Strategy**:
- Configuration management tests
- Hybrid routing logic tests
- Dynamic switching tests

**Tasks**:
- [ ] **RED**: Write failing tests for hybrid mode
  - Test file: `tests/test_hybrid_mode.py`
  - Test configuration-based model selection
  - Test intelligent routing (quality-based, performance-based)
  - Test seamless switching between OpenAI and local AI
  - Test configuration hot-reloading

- [ ] **GREEN**: Implement hybrid mode system
  - File: `src/local_ai/hybrid_router.py`
  - File: `src/local_ai/config_manager.py`
  - Configuration-based model selection
  - Intelligent routing based on quality and performance
  - Seamless fallback mechanisms
  - Hot-reloadable configuration

- [ ] **REFACTOR**: Enhance hybrid mode intelligence
  - Add machine learning-based routing decisions
  - Implement user-specific model preferences
  - Add advanced fallback strategies
  - Optimize configuration management

**Quality Gate**:
- [ ] Configuration management works reliably
- [ ] Hybrid routing makes intelligent decisions
- [ ] Fallback mechanisms tested and working
- [ ] Hot-reloading doesn't disrupt service
- [ ] Manual test: Can switch between modes seamlessly

**Dependencies**: Phase 4 complete
**Coverage Target**: 80% for hybrid mode components

---

### Phase 6: System Integration & Production Readiness (4-5 hours)
**Goal**: Integrate with existing system and prepare for production deployment

**Test Strategy**:
- End-to-end integration tests
- Production readiness tests
- Comprehensive regression tests

**Tasks**:
- [ ] **RED**: Write failing tests for full system integration
  - Test file: `tests/test_full_integration.py`
  - Test complete counseling workflow with local AI
  - Test all existing functionality preservation
  - Test production deployment scenarios
  - Test monitoring and alerting systems

- [ ] **GREEN**: Integrate with existing MindBridge system
  - Modify: `src/counselor.py` - integrate LocalAI option
  - Modify: `src/emotion_classifier.py` - support local models
  - Add: Production monitoring and alerting
  - Add: Deployment scripts and documentation

- [ ] **REFACTOR**: Polish for production deployment
  - Comprehensive error handling and logging
  - Performance optimization for production load
  - Security hardening and validation
  - Complete documentation and deployment guides

**Quality Gate**:
- [ ] All existing functionality preserved (regression tests pass)
- [ ] Complete counseling workflow works with local AI
- [ ] Production monitoring and alerting functional
- [ ] Security validation passed
- [ ] Manual test: Full counseling session works flawlessly

**Dependencies**: Phase 5 complete
**Coverage Target**: 85% overall system coverage

---

## Risk Assessment

| Risk | Probability | Impact | Mitigation Strategy |
|------|-------------|--------|-------------------|
| **Korean counseling quality degradation** | High | Critical | Implement comprehensive quality assessment, maintain OpenAI fallback, extensive testing with Korean counseling scenarios |
| **Severe performance degradation** | High | High | Early performance monitoring, automatic fallback, resource usage limits, model optimization |
| **Memory exhaustion with local models** | High | High | Memory monitoring, automatic model switching, resource limits, lightweight model options |
| **Safety mechanism failure** | Medium | Critical | Comprehensive safety testing, preserve existing mechanisms, dual validation systems |
| **Complex hybrid mode bugs** | Medium | Medium | Extensive integration testing, gradual rollout, comprehensive logging |
| **Korean model availability/licensing** | Medium | Medium | Test multiple model sources, legal review, fallback options |
| **User experience degradation** | Medium | High | A/B testing, user feedback collection, quality metrics monitoring |

## Enhanced Rollback Strategy

### Immediate Emergency Rollback (< 1 minute):
1. Set `USE_LOCAL_AI=false` environment variable
2. Restart application
3. System immediately reverts to OpenAI API only

### Phase-by-Phase Rollback:

**Phase 1**: Remove evaluation framework, no system impact
**Phase 2**: Disable LocalAIAdapter, system continues with OpenAI
**Phase 3**: Revert quality assessment, maintain basic functionality  
**Phase 4**: Restore original performance settings
**Phase 5**: Remove hybrid mode, use single model approach
**Phase 6**: Complete rollback to original system state

### Data Safety:
- All original configurations backed up before changes
- Vector store preserved (already local)
- No data loss during rollback process
- Gradual rollback testing in development environment

## Test Coverage Requirements

### Enhanced Coverage Targets:
- **Safety-critical code**: ≥95% (risk detection, emergency responses)
- **Korean quality assessment**: ≥90% (counseling quality metrics)
- **Performance management**: ≥85% (resource monitoring, optimization)
- **New Local AI modules**: ≥80% (adapters, services, routers)
- **Modified existing modules**: Maintain existing coverage
- **Integration tests**: Cover all critical counseling workflows
- **End-to-end tests**: Complete counseling sessions with quality validation

### Specialized Test Commands:
```bash
# Run all tests with comprehensive coverage
pytest tests/ -v --cov=src --cov-report=html --cov-report=term --cov-fail-under=80

# Run safety-critical tests only
pytest tests/test_safety/ -v --cov=src/counselor.py --cov-fail-under=95

# Run Korean quality tests
pytest tests/test_korean_quality.py -v --benchmark-only

# Run performance tests with memory profiling
pytest tests/test_performance/ -v --memray

# Run integration tests
pytest tests/test_integration.py -v --timeout=30

# Run A/B testing validation
pytest tests/test_ab_testing.py -v
```

### Quality Gate Commands:
```bash
# Enhanced linting for counseling AI
flake8 src/ tests/ --max-line-length=100 --ignore=E203,W503
black --check src/ tests/ --line-length=100

# Type checking with strict mode
mypy src/ --strict --ignore-missing-imports

# Security check with counseling-specific rules
bandit -r src/ -f json -o security_report.json

# Dependency vulnerability check
pip-audit --format=json --output=audit_report.json

# Korean text quality validation
python scripts/validate_korean_responses.py

# Memory usage profiling
python scripts/profile_memory_usage.py
```

## Progress Tracking

### Phase Completion Status:
- [x] Phase 1: Environment Setup & Model Evaluation ✅ **COMPLETED**
- [x] Phase 2: Local AI Adapter with Safety Preservation ✅ **COMPLETED**
- [x] Phase 3: Korean Language Quality Assurance System ✅ **COMPLETED**
- [ ] Phase 4: Performance Optimization & Resource Management
- [ ] Phase 5: Hybrid Mode & Configuration Management
- [ ] Phase 6: System Integration & Production Readiness

### Critical Success Metrics:
- [ ] Korean counseling quality ≥ 85% of OpenAI baseline
- [ ] Response time ≤ 10 seconds (vs current ~7 seconds)
- [ ] Memory usage ≤ 8GB total system
- [ ] Zero safety mechanism regressions
- [ ] 100% existing functionality preserved
- [ ] Successful A/B testing with positive results

### Quality Gates Passed:
- [x] Phase 1: Model evaluation and performance benchmarks ✅
- [x] Phase 2: Safety mechanism preservation validation ✅
- [x] Phase 3: Korean quality assessment framework ✅
- [ ] Phase 4: Performance optimization validation
- [ ] Phase 5: Hybrid mode reliability testing
- [ ] Phase 6: Production readiness certification

## Notes & Learnings

### Phase 1 Notes:
**Completed: 2025-01-02**
- ✅ Successfully installed Ollama with multiple models (llama3.2:3b, qwen3:8b, etc.)
- ✅ Implemented comprehensive Korean quality evaluation framework (89% test coverage)
- ✅ Performance benchmarks show acceptable response times (0.9-8s range)
- ✅ Memory usage within acceptable limits (32MB process, 76% system)
- ✅ Quality assessment distinguishes good vs poor Korean counseling responses
- 🔍 **Key Learning**: Local models can generate Korean responses but quality varies significantly
- 🔍 **Performance**: Response times acceptable for MVP (≤15s), actual times 1-8 seconds
- 🔍 **Quality**: Need careful model selection for counseling-appropriate responses

### Phase 2 Notes:
**Completed: 2025-01-02**
- ✅ Successfully implemented LocalAIAdapter with ChatOpenAI interface compatibility
- ✅ Preserved all existing safety mechanisms (risk detection, emergency responses)
- ✅ Implemented SafetyManager with comprehensive risk pattern detection
- ✅ Added OpenAI fallback mechanism for local model failures
- ✅ All 14 tests passing with comprehensive safety validation
- ✅ Interface compatibility verified - drop-in replacement for ChatOpenAI
- 🔍 **Key Learning**: Safety preservation is critical - all original risk keywords and emergency responses maintained
- 🔍 **Architecture**: Modular design allows easy extension and testing
- 🔍 **Quality**: 82% test coverage for LocalAIAdapter, comprehensive safety validation

### Phase 3 Notes:
**Completed: 2025-01-02**
- ✅ 한국어 품질 평가 시스템 성공적으로 구현 (KoreanQualityAssessor)
- ✅ 포괄적인 품질 메트릭: 문법, 자연스러움, 상담 톤, 공감, 문화적 적절성
- ✅ A/B 테스트 프레임워크 구현 (ABTestingFramework)
- ✅ 통계적 유의성 검증 및 상세 비교 리포트 생성
- ✅ 실시간 품질 모니터링 및 알림 시스템
- ✅ 21개 테스트 모두 통과, 100% 품질 구분 정확도
- 🔍 **핵심 학습**: 한국어 상담 품질을 자동으로 평가할 수 있는 시스템 구축 성공
- 🔍 **성능**: 좋은 응답 vs 나쁜 응답을 명확히 구분 (0.884 vs 0.500 점수)
- 🔍 **품질**: A/B 테스트로 OpenAI와 로컬 AI 응답을 객관적으로 비교 가능

### Phase 4 Notes:
*[To be filled during implementation]*

### Phase 5 Notes:
*[To be filled during implementation]*

### Overall Learnings:
*[To be filled during implementation]*

---

## Next Steps After Plan Completion

1. **Setup Development Environment**:
   - Install Ollama locally
   - Download Korean language models
   - Setup testing framework

2. **Begin Phase 1**:
   - Create test directory structure
   - Write first failing tests
   - Start TDD cycle

3. **Continuous Monitoring**:
   - Track test coverage
   - Monitor performance metrics
   - Document any deviations from plan

## Pre-Implementation Checklist

### Environment Preparation:
- [ ] **System Requirements Verified**:
  - RAM: ≥16GB (recommended 32GB for comfortable local LLM usage)
  - Storage: ≥50GB free space for models
  - CPU: Multi-core processor (8+ cores recommended)
  - GPU: Optional but recommended (≥8GB VRAM)

- [ ] **Development Tools Installed**:
  - Python 3.9+ with virtual environment
  - Git for version control
  - Docker (for containerized testing)
  - Memory profiling tools (memray, memory_profiler)

- [ ] **Local AI Platforms Evaluated**:
  - Ollama installed and tested
  - Hugging Face transformers library ready
  - Korean language models identified and tested
  - Performance benchmarks completed

### Safety Validation Preparation:
- [ ] **Existing Safety Mechanisms Documented**:
  - Risk keyword detection logic mapped
  - Emergency response workflows documented
  - Safety test cases identified and preserved

- [ ] **Korean Counseling Quality Baseline**:
  - Current OpenAI response quality measured
  - Korean counseling scenarios collected for testing
  - Quality assessment criteria defined

### Backup and Recovery:
- [ ] **Complete System Backup**:
  - Source code backed up to version control
  - Configuration files preserved
  - Vector store and knowledge base backed up
  - Environment settings documented

- [ ] **Rollback Procedures Tested**:
  - Emergency rollback procedure validated
  - Backup restoration tested
  - Rollback timing measured (should be < 5 minutes)

## Success Criteria Definition

### Minimum Viable Product (MVP) Criteria:
1. **Functional**: Local AI can generate Korean counseling responses
2. **Safe**: All existing safety mechanisms preserved and functional
3. **Performance**: Response time ≤ 15 seconds (relaxed for MVP)
4. **Quality**: Korean responses are grammatically correct and contextually appropriate
5. **Reliable**: System can fallback to OpenAI seamlessly on any failure

### Production Ready Criteria:
1. **Performance**: Response time ≤ 10 seconds consistently
2. **Quality**: Korean counseling quality ≥ 85% of OpenAI baseline
3. **Reliability**: 99.9% uptime with automatic failover
4. **Resource Efficiency**: Memory usage ≤ 8GB, CPU usage ≤ 80%
5. **Monitoring**: Comprehensive monitoring and alerting in place
6. **Documentation**: Complete deployment and maintenance documentation

### Excellence Criteria (Stretch Goals):
1. **Performance**: Response time ≤ 5 seconds
2. **Quality**: Korean counseling quality ≥ 95% of OpenAI baseline
3. **Intelligence**: Context-aware model selection based on query type
4. **Efficiency**: Reduced operational costs by ≥ 70%
5. **Innovation**: Advanced features like emotion-aware model selection

---

## Final Implementation Notes

**This plan represents a comprehensive, safety-first approach to migrating a critical counseling AI system to local models. The extended timeline (18-25 hours) reflects the complexity and importance of maintaining high-quality, safe Korean counseling capabilities.**

**Key Success Factors:**
- Never compromise on safety mechanisms
- Maintain or improve Korean language quality
- Implement comprehensive monitoring from day one
- Plan for gradual rollout and easy rollback
- Test extensively with real counseling scenarios

**Remember: This is a counseling AI system where quality and safety are paramount. Take time to validate each phase thoroughly before proceeding.**