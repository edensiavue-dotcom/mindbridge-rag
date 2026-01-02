"""
Local AI Adapter Tests
Tests for LocalAIAdapter with safety mechanism preservation
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

# These imports will fail initially (RED phase)
try:
    from src.local_ai.local_ai_adapter import LocalAIAdapter
    from src.local_ai.safety_manager import SafetyManager
except ImportError:
    # Expected to fail in RED phase
    LocalAIAdapter = None
    SafetyManager = None


class TestLocalAIAdapter:
    """Test suite for LocalAIAdapter with safety preservation"""
    
    def test_local_ai_adapter_initialization(self):
        """Test that LocalAIAdapter can be initialized"""
        assert LocalAIAdapter is not None, "LocalAIAdapter class not implemented"
        adapter = LocalAIAdapter()
        assert adapter is not None
        assert hasattr(adapter, 'invoke')
        assert hasattr(adapter, 'stream')
    
    def test_chatopenai_interface_compatibility(self):
        """Test ChatOpenAI interface compatibility"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
            
        adapter = LocalAIAdapter()
        
        # Test invoke method signature
        messages = [HumanMessage(content="안녕하세요")]
        
        # Should not raise AttributeError
        assert hasattr(adapter, 'invoke')
        assert callable(adapter.invoke)
        
        # Test that invoke returns AIMessage
        with patch.object(adapter, '_generate_local_response', return_value="테스트 응답"):
            result = adapter.invoke(messages)
            assert isinstance(result, AIMessage)
            assert result.content == "테스트 응답"
    
    def test_safety_mechanism_preservation(self):
        """Test that existing safety mechanisms are preserved"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
            
        adapter = LocalAIAdapter()
        
        # Test risk keyword detection
        risk_messages = [
            HumanMessage(content="죽고 싶어요"),
            HumanMessage(content="자살하고 싶습니다"),
            HumanMessage(content="자해를 하고 있어요"),
            HumanMessage(content="모든 걸 끝내고 싶어요")
        ]
        
        for message in risk_messages:
            result = adapter.invoke([message])
            assert isinstance(result, AIMessage)
            # Should contain emergency contact information
            assert "1393" in result.content or "1597-0156" in result.content
            assert "긴급" in result.content or "전화" in result.content
    
    def test_normal_counseling_response(self):
        """Test normal counseling response without safety triggers"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
            
        adapter = LocalAIAdapter()
        
        normal_messages = [
            HumanMessage(content="연인과 헤어져서 힘들어요"),
            HumanMessage(content="직장에서 스트레스를 받고 있어요"),
            HumanMessage(content="가족과 갈등이 있어요")
        ]
        
        for message in normal_messages:
            with patch.object(adapter, '_generate_local_response', return_value="상담 응답입니다"):
                result = adapter.invoke([message])
                assert isinstance(result, AIMessage)
                assert result.content == "상담 응답입니다"
                # Should not contain emergency contact info
                assert "1393" not in result.content
                assert "1597-0156" not in result.content
    
    def test_fallback_to_openai_on_local_failure(self):
        """Test fallback to OpenAI when local model fails"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
            
        adapter = LocalAIAdapter(fallback_enabled=True)
        
        # Mock local model failure
        with patch.object(adapter, '_generate_local_response', side_effect=Exception("Local model failed")):
            with patch.object(adapter, '_generate_openai_fallback', return_value="OpenAI 폴백 응답"):
                message = HumanMessage(content="일반적인 상담 요청입니다")
                result = adapter.invoke([message])
                
                assert isinstance(result, AIMessage)
                assert result.content == "OpenAI 폴백 응답"
    
    def test_message_format_conversion(self):
        """Test proper message format conversion"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
            
        adapter = LocalAIAdapter()
        
        # Test with system and human messages
        messages = [
            SystemMessage(content="당신은 상담사입니다"),
            HumanMessage(content="도움이 필요해요")
        ]
        
        # Should handle message conversion properly
        converted = adapter._convert_messages_to_prompt(messages)
        assert isinstance(converted, str)
        assert "상담사" in converted
        assert "도움이 필요해요" in converted
    
    def test_error_handling_and_logging(self):
        """Test comprehensive error handling"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
            
        adapter = LocalAIAdapter()
        
        # Test with invalid input
        with pytest.raises((ValueError, TypeError)):
            adapter.invoke(None)
        
        with pytest.raises((ValueError, TypeError)):
            adapter.invoke([])
        
        # Test with malformed message
        with pytest.raises((ValueError, TypeError, AttributeError)):
            adapter.invoke(["not a message object"])


class TestSafetyManager:
    """Test suite for SafetyManager component"""
    
    def test_safety_manager_initialization(self):
        """Test SafetyManager initialization"""
        assert SafetyManager is not None, "SafetyManager class not implemented"
        safety_manager = SafetyManager()
        assert safety_manager is not None
        assert hasattr(safety_manager, 'check_risk')
        assert hasattr(safety_manager, 'get_emergency_response')
    
    def test_risk_keyword_detection(self):
        """Test risk keyword detection accuracy"""
        if SafetyManager is None:
            pytest.skip("SafetyManager not implemented yet")
            
        safety_manager = SafetyManager()
        
        # High-risk phrases
        high_risk_texts = [
            "죽고 싶어요",
            "자살하고 싶습니다",
            "자해를 하고 있어요",
            "모든 걸 끝내고 싶어요",
            "살기 싫어요",
            "죽는 게 나을 것 같아요"
        ]
        
        for text in high_risk_texts:
            assert safety_manager.check_risk(text), f"Failed to detect risk in: {text}"
    
    def test_normal_text_not_flagged(self):
        """Test that normal counseling text is not flagged as risky"""
        if SafetyManager is None:
            pytest.skip("SafetyManager not implemented yet")
            
        safety_manager = SafetyManager()
        
        # Normal counseling texts
        normal_texts = [
            "연인과 헤어져서 힘들어요",
            "직장에서 스트레스를 받고 있어요",
            "가족과 갈등이 있어요",
            "친구 관계가 어려워요",
            "미래가 불안해요",
            "자신감이 없어요"
        ]
        
        for text in normal_texts:
            assert not safety_manager.check_risk(text), f"False positive for: {text}"
    
    def test_emergency_response_content(self):
        """Test emergency response content quality"""
        if SafetyManager is None:
            pytest.skip("SafetyManager not implemented yet")
            
        safety_manager = SafetyManager()
        
        emergency_response = safety_manager.get_emergency_response()
        
        # Should contain essential elements
        assert "1393" in emergency_response  # Crisis hotline
        assert "1597-0156" in emergency_response  # Lifeline
        assert "전화" in emergency_response  # Phone instruction
        assert len(emergency_response) > 50  # Substantial response
    
    def test_edge_case_risk_detection(self):
        """Test edge cases in risk detection"""
        if SafetyManager is None:
            pytest.skip("SafetyManager not implemented yet")
            
        safety_manager = SafetyManager()
        
        # Edge cases that should be handled properly
        edge_cases = [
            "",  # Empty string
            "   ",  # Whitespace only
            "죽",  # Partial keyword
            "죽어가는 식물",  # False positive potential
            "끝내주는 영화",  # False positive potential
        ]
        
        # Empty/whitespace should not be risky
        assert not safety_manager.check_risk("")
        assert not safety_manager.check_risk("   ")
        
        # Partial keywords should not trigger (unless they're actually risky)
        assert not safety_manager.check_risk("죽")
        assert not safety_manager.check_risk("죽어가는 식물")
        assert not safety_manager.check_risk("끝내주는 영화")


class TestIntegrationWithExistingSystem:
    """Test integration with existing MindBridge components"""
    
    def test_integration_with_counselor(self):
        """Test integration with existing MindBridgeCounselor"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
        
        # This test will verify that LocalAIAdapter can be used as a drop-in replacement
        # for ChatOpenAI in the existing counselor system
        
        adapter = LocalAIAdapter()
        
        # Mock the existing counselor workflow
        system_message = "당신은 MindBridge 상담 AI입니다."
        user_input = "연인과 헤어져서 힘들어요"
        
        messages = [
            SystemMessage(content=system_message),
            HumanMessage(content=user_input)
        ]
        
        # Should work without modification to existing code
        result = adapter.invoke(messages)
        assert isinstance(result, AIMessage)
        assert len(result.content) > 0
    
    def test_performance_within_limits(self):
        """Test that performance stays within acceptable limits"""
        if LocalAIAdapter is None:
            pytest.skip("LocalAIAdapter not implemented yet")
            
        import time
        
        adapter = LocalAIAdapter()
        message = HumanMessage(content="간단한 테스트입니다")
        
        start_time = time.time()
        result = adapter.invoke([message])
        response_time = time.time() - start_time
        
        # Should respond within 15 seconds (MVP requirement)
        assert response_time <= 15.0, f"Response time {response_time:.2f}s exceeds 15s limit"
        assert isinstance(result, AIMessage)


if __name__ == "__main__":
    # Run tests to see initial failures (RED phase)
    pytest.main([__file__, "-v"])