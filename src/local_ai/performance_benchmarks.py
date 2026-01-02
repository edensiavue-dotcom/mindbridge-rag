"""
Performance Benchmarks
Measures performance metrics for local AI models
"""
import time
import psutil
import threading
from typing import Dict, Any
from .model_evaluator import ModelEvaluator


class PerformanceBenchmarks:
    """Measures and monitors performance of local AI models"""
    
    def __init__(self):
        self.evaluator = ModelEvaluator()
        self.process = psutil.Process()
    
    def measure_response_time(self, test_input: str) -> Dict[str, Any]:
        """Measure response time and resource usage for a test input"""
        # Get initial system state
        initial_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        initial_cpu_percent = psutil.cpu_percent(interval=None)
        
        start_time = time.time()
        
        try:
            # Use first available model for testing
            available_models = self.evaluator.get_available_models()
            if not available_models:
                raise Exception("No models available for testing")
            
            model_name = available_models[0]
            result = self.evaluator.evaluate_model(model_name, test_input)
            
            end_time = time.time()
            response_time = end_time - start_time
            
            # Get final system state
            final_memory = self.process.memory_info().rss / 1024 / 1024  # MB
            final_cpu_percent = psutil.cpu_percent(interval=0.1)
            
            return {
                'response_time': response_time,
                'memory_usage': final_memory - initial_memory,
                'cpu_usage': final_cpu_percent,
                'success': result['success'],
                'model_used': model_name
            }
            
        except Exception as e:
            return {
                'response_time': time.time() - start_time,
                'memory_usage': 0,
                'cpu_usage': 0,
                'success': False,
                'error': str(e)
            }
    
    def measure_memory_usage(self) -> Dict[str, float]:
        """Measure current memory usage"""
        memory_info = self.process.memory_info()
        system_memory = psutil.virtual_memory()
        
        current_memory_mb = memory_info.rss / 1024 / 1024
        peak_memory_mb = memory_info.peak_wss / 1024 / 1024 if hasattr(memory_info, 'peak_wss') else current_memory_mb
        
        return {
            'current_memory_mb': current_memory_mb,
            'peak_memory_mb': peak_memory_mb,
            'system_memory_total_gb': system_memory.total / 1024 / 1024 / 1024,
            'system_memory_used_percent': system_memory.percent
        }
    
    def benchmark_model_loading(self, model_name: str) -> Dict[str, Any]:
        """Benchmark model loading time and memory impact"""
        initial_memory = self.process.memory_info().rss / 1024 / 1024
        
        start_time = time.time()
        
        try:
            # Test model with a simple prompt
            test_result = self.evaluator.evaluate_model(model_name, "안녕하세요")
            loading_time = time.time() - start_time
            
            final_memory = self.process.memory_info().rss / 1024 / 1024
            memory_increase = final_memory - initial_memory
            
            return {
                'model_name': model_name,
                'loading_time': loading_time,
                'memory_increase_mb': memory_increase,
                'success': test_result['success']
            }
            
        except Exception as e:
            return {
                'model_name': model_name,
                'loading_time': time.time() - start_time,
                'memory_increase_mb': 0,
                'success': False,
                'error': str(e)
            }
    
    def run_stress_test(self, num_requests: int = 5, concurrent: bool = False) -> Dict[str, Any]:
        """Run stress test with multiple requests"""
        test_prompts = [
            "연인과 헤어져서 힘들어요",
            "직장에서 스트레스를 받고 있어요",
            "가족과 갈등이 있어요",
            "친구 관계가 어려워요",
            "미래가 불안해요"
        ]
        
        results = []
        start_time = time.time()
        
        if concurrent:
            # Concurrent execution (simplified for MVP)
            threads = []
            for i in range(min(num_requests, len(test_prompts))):
                prompt = test_prompts[i % len(test_prompts)]
                thread = threading.Thread(
                    target=lambda p=prompt: results.append(self.measure_response_time(p))
                )
                threads.append(thread)
                thread.start()
            
            for thread in threads:
                thread.join()
        else:
            # Sequential execution
            for i in range(num_requests):
                prompt = test_prompts[i % len(test_prompts)]
                result = self.measure_response_time(prompt)
                results.append(result)
        
        total_time = time.time() - start_time
        
        # Calculate statistics
        successful_requests = [r for r in results if r.get('success', False)]
        response_times = [r['response_time'] for r in successful_requests]
        
        return {
            'total_requests': num_requests,
            'successful_requests': len(successful_requests),
            'total_time': total_time,
            'average_response_time': sum(response_times) / len(response_times) if response_times else 0,
            'max_response_time': max(response_times) if response_times else 0,
            'min_response_time': min(response_times) if response_times else 0,
            'concurrent': concurrent
        }