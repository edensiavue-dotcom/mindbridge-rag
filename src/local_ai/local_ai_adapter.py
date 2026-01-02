"""
Local AI Adapter
ChatOpenAI-compatible adapter for local AI models with safety preservation
"""
import time
import logging
from typing import List, Dict, Any, Optional, Union
import requests
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain_openai import ChatOpenAI
from .safety_manager import SafetyManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LocalAIAdapter:
    """
    Local AI Adapter that maintains ChatOpenAI interface compatibility
    while preserving all existing safety mechanisms
    """
    
    def __init__(self, 
                 model_name: str = "llama3.2:3b",
                 ollama_base_url: str = "http://localhost:11434",
                 fallback_enabled: bool = True,
                 temperature: float = 0.7,
                 max_tokens: int = 1000):
        """
        Initialize LocalAIAdapter with safety preservation
        
        Args:
            model_name: Name of the local model to use
            ollama_base_url: Base URL for Ollama API
            fallback_enabled: Whether to enable OpenAI fallback
            temperature: Model temperature parameter
            max_tokens: Maximum tokens to generate
        """
        self.model_name = model_name.replace('ollama:', '')  # Clean model name
        self.ollama_base_url = ollama_base_url
        self.fallback_enabled = fallback_enabled
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # Initialize safety manager
        self.safety_manager = SafetyManager()
        
        # Initialize OpenAI fallback if enabled
        self.openai_fallback = None
        if fallback_enabled:
            try:
                self.openai_fallback = ChatOpenAI(model="gpt-4o", temperature=temperature)
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI fallback: {e}")
                self.openai_fallback = None
        
        logger.info(f"LocalAIAdapter initialized with model: {self.model_name}")
    
    def invoke(self, messages: List[BaseMessage], **kwargs) -> AIMessage:
        """
        ChatOpenAI-compatible invoke method with safety preservation
        
        Args:
            messages: List of messages to process
            **kwargs: Additional parameters
            
        Returns:
            AIMessage with generated response
            
        Raises:
            ValueError: If messages are invalid
            TypeError: If message format is incorrect
        """
        if not messages:
            raise ValueError("Messages list cannot be empty")
        
        if not isinstance(messages, list):
            raise TypeError("Messages must be a list")
        
        # Validate message types
        for msg in messages:
            if not isinstance(msg, BaseMessage):
                raise TypeError("All messages must be BaseMessage instances")
        
        try:
            # Extract user input for safety check
            user_input = self._extract_user_input(messages)
            
            # Check for safety risks first
            if self.safety_manager.check_risk(user_input):
                logger.warning("Risk detected in user input, returning emergency response")
                emergency_response = self.safety_manager.get_emergency_response()
                return AIMessage(content=emergency_response)
            
            # Generate normal response using local model
            response_content = self._generate_local_response(messages)
            return AIMessage(content=response_content)
            
        except Exception as e:
            logger.error(f"Error in LocalAIAdapter.invoke: {e}")
            
            # Try OpenAI fallback if enabled
            if self.fallback_enabled:
                try:
                    logger.info("Attempting OpenAI fallback")
                    fallback_response = self._generate_openai_fallback(messages)
                    # Handle case where fallback returns string (for testing)
                    if isinstance(fallback_response, str):
                        return AIMessage(content=fallback_response)
                    return fallback_response
                except Exception as fallback_error:
                    logger.error(f"OpenAI fallback also failed: {fallback_error}")
            
            # If all else fails, raise the original error
            raise e
    
    def stream(self, messages: List[BaseMessage], **kwargs):
        """
        ChatOpenAI-compatible stream method (placeholder implementation)
        
        Args:
            messages: List of messages to process
            **kwargs: Additional parameters
            
        Yields:
            Streaming response chunks
        """
        # For now, just return the full response as a single chunk
        # TODO: Implement proper streaming in future iterations
        response = self.invoke(messages, **kwargs)
        yield response
    
    def _extract_user_input(self, messages: List[BaseMessage]) -> str:
        """
        Extract user input from messages for safety checking
        
        Args:
            messages: List of messages
            
        Returns:
            Combined user input text
        """
        user_inputs = []
        for message in messages:
            if isinstance(message, HumanMessage):
                user_inputs.append(message.content)
        
        return " ".join(user_inputs)
    
    def _generate_local_response(self, messages: List[BaseMessage]) -> str:
        """
        Generate response using local Ollama model
        
        Args:
            messages: List of messages to process
            
        Returns:
            Generated response text
            
        Raises:
            Exception: If local model generation fails
        """
        # Convert messages to prompt format
        prompt = self._convert_messages_to_prompt(messages)
        
        # Call Ollama API
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_predict": self.max_tokens
            }
        }
        
        try:
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get('response', '').strip()
                
                if not generated_text:
                    raise Exception("Empty response from local model")
                
                return generated_text
            else:
                raise Exception(f"Ollama API error: {response.status_code} - {response.text}")
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Failed to connect to Ollama: {e}")
    
    def _convert_messages_to_prompt(self, messages: List[BaseMessage]) -> str:
        """
        Convert LangChain messages to prompt format for local model
        
        Args:
            messages: List of LangChain messages
            
        Returns:
            Formatted prompt string
        """
        prompt_parts = []
        
        for message in messages:
            if isinstance(message, SystemMessage):
                prompt_parts.append(f"System: {message.content}")
            elif isinstance(message, HumanMessage):
                prompt_parts.append(f"Human: {message.content}")
            elif isinstance(message, AIMessage):
                prompt_parts.append(f"Assistant: {message.content}")
        
        # Add assistant prompt at the end
        prompt_parts.append("Assistant:")
        
        return "\n\n".join(prompt_parts)
    
    def _generate_openai_fallback(self, messages: List[BaseMessage]):
        """
        Generate response using OpenAI fallback
        
        Args:
            messages: List of messages to process
            
        Returns:
            AIMessage from OpenAI or string for testing
            
        Raises:
            Exception: If OpenAI fallback fails
        """
        if not self.openai_fallback:
            raise Exception("OpenAI fallback not available")
        
        logger.info("Using OpenAI fallback for response generation")
        return self.openai_fallback.invoke(messages)