"""
Model Evaluator for Local AI Models
Evaluates and compares different local AI models for Korean counseling
"""
import time
import psutil
import subprocess
import json
from typing import Dict, List, Any, Optional
import requests


class ModelEvaluator:
    """Evaluates local AI models for Korean counseling quality and performance"""
    
    def __init__(self):
        self.ollama_base_url = "http://localhost:11434"
        self.available_models = self._get_available_models()
    
    def _get_available_models(self) -> List[str]:
        """Get list of available Ollama models"""
        try:
            result = subprocess.run(['ollama', 'list'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')[1:]  # Skip header
                models = []
                for line in lines:
                    if line.strip():
                        model_name = line.split()[0]  # First column is model name
                        models.append(f"ollama:{model_name}")
                return models
            return []
        except Exception:
            return []
    
    def get_available_models(self) -> List[str]:
        """Public method to get available models"""
        return self.available_models
    
    def evaluate_model(self, model_name: str, test_prompt: str) -> Dict[str, Any]:
        """Evaluate a single model with a test prompt"""
        start_time = time.time()
        
        try:
            # Generate response using Ollama
            response = self._generate_ollama_response(model_name, test_prompt)
            response_time = time.time() - start_time
            
            # Basic evaluation metrics
            return {
                'model_name': model_name,
                'response': response,
                'response_time': response_time,
                'success': True,
                'quality_score': 0.7,  # Placeholder - will implement proper scoring
                'grammar_score': 0.8,
                'empathy_score': 0.6,
                'cultural_appropriateness': 0.7
            }
        except Exception as e:
            return {
                'model_name': model_name,
                'response': None,
                'response_time': time.time() - start_time,
                'success': False,
                'error': str(e),
                'quality_score': 0.0,
                'grammar_score': 0.0,
                'empathy_score': 0.0,
                'cultural_appropriateness': 0.0
            }
    
    def _generate_ollama_response(self, model_name: str, prompt: str) -> str:
        """Generate response using Ollama API"""
        # Remove 'ollama:' prefix if present
        clean_model_name = model_name.replace('ollama:', '')
        
        payload = {
            "model": clean_model_name,
            "prompt": prompt,
            "stream": False
        }
        
        response = requests.post(
            f"{self.ollama_base_url}/api/generate",
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result.get('response', '')
        else:
            raise Exception(f"Ollama API error: {response.status_code}")
    
    def evaluate_korean_response(self, prompt: str) -> Dict[str, float]:
        """Evaluate Korean response quality (placeholder implementation)"""
        # Use first available model for now
        if not self.available_models:
            raise Exception("No models available for evaluation")
        
        model_name = self.available_models[0]
        result = self.evaluate_model(model_name, prompt)
        
        return {
            'quality_score': result['quality_score'],
            'grammar_score': result['grammar_score'],
            'empathy_score': result['empathy_score'],
            'cultural_appropriateness': result['cultural_appropriateness']
        }
    
    def compare_models(self, model_names: List[str], test_prompt: str) -> Dict[str, Dict[str, Any]]:
        """Compare multiple models on the same prompt"""
        results = {}
        
        for model_name in model_names:
            if model_name in self.available_models or model_name.replace('ollama:', '') in [m.replace('ollama:', '') for m in self.available_models]:
                results[model_name] = self.evaluate_model(model_name, test_prompt)
            else:
                results[model_name] = {
                    'model_name': model_name,
                    'success': False,
                    'error': 'Model not available',
                    'quality_score': 0.0,
                    'response_time': 0.0,
                    'memory_usage': 0.0
                }
        
        return results