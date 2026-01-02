"""
Model Switcher
Manages automatic switching between different local AI models based on performance and resource constraints
"""
import logging
import statistics
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from .resource_monitor import ResourceMonitor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelSwitcher:
    """
    Model Switcher for automatic model selection based on performance and resources
    """
    
    def __init__(self):
        """Initialize Model Switcher"""
        self.registered_models = {}
        self.current_model = None
        self.auto_switching_enabled = False
        self.switch_callback = None
        self.resource_monitor = None
        
        # Performance tracking per model
        self.model_performance = {}
        
        # Switching history
        self.switch_history = []
        
        logger.info("ModelSwitcher initialized")
    
    def register_model(self, name: str, memory_requirement: int, performance_tier: str, **kwargs):
        """
        Register a model with its characteristics
        
        Args:
            name: Model name
            memory_requirement: Memory requirement in MB
            performance_tier: Performance tier (lightweight, balanced, fast, high_quality)
            **kwargs: Additional model parameters
        """
        model_info = {
            'name': name,
            'memory_requirement': memory_requirement,
            'performance_tier': performance_tier,
            'registered_at': datetime.now(),
            **kwargs
        }
        
        self.registered_models[name] = model_info
        
        # Initialize performance tracking
        self.model_performance[name] = {
            'response_times': [],
            'quality_scores': [],
            'usage_count': 0,
            'last_used': None
        }
        
        logger.info(f"Model registered: {name} ({performance_tier}, {memory_requirement}MB)")
    
    def get_registered_models(self) -> List[Dict[str, Any]]:
        """Get list of registered models"""
        return list(self.registered_models.values())
    
    def switch_model(self, model_name: str, reason: str = "manual") -> bool:
        """
        Switch to a specific model
        
        Args:
            model_name: Name of model to switch to
            reason: Reason for switching
            
        Returns:
            True if switch was successful, False otherwise
        """
        if model_name not in self.registered_models:
            logger.error(f"Model {model_name} not registered")
            return False
        
        old_model = self.current_model
        self.current_model = model_name
        
        # Record switch in history
        switch_event = {
            'old_model': old_model,
            'new_model': model_name,
            'reason': reason,
            'timestamp': datetime.now()
        }
        self.switch_history.append(switch_event)
        
        # Update model usage
        self.model_performance[model_name]['usage_count'] += 1
        self.model_performance[model_name]['last_used'] = datetime.now()
        
        # Trigger callback if set
        if self.switch_callback:
            self.switch_callback(old_model, model_name, reason)
        
        logger.info(f"Switched from {old_model} to {model_name} (reason: {reason})")
        return True
    
    def get_current_model(self) -> Optional[str]:
        """Get currently active model"""
        return self.current_model
    
    def enable_auto_switching(self):
        """Enable automatic model switching"""
        self.auto_switching_enabled = True
        logger.info("Auto-switching enabled")
    
    def disable_auto_switching(self):
        """Disable automatic model switching"""
        self.auto_switching_enabled = False
        logger.info("Auto-switching disabled")
    
    def set_switch_callback(self, callback: Callable[[Optional[str], str, str], None]):
        """Set callback function for model switches"""
        self.switch_callback = callback
        logger.info("Switch callback set")
    
    def set_resource_monitor(self, resource_monitor: ResourceMonitor):
        """Set resource monitor for auto-switching decisions"""
        self.resource_monitor = resource_monitor
        logger.info("Resource monitor integrated with model switcher")
    
    def auto_switch_on_load(self) -> bool:
        """
        Automatically switch model based on current system load
        
        Returns:
            True if model was switched, False otherwise
        """
        if not self.auto_switching_enabled:
            return False
        
        # If no resource monitor is set, create a temporary one
        if not self.resource_monitor:
            self.resource_monitor = ResourceMonitor()
        
        # Get current resource usage
        memory_usage = self.resource_monitor.get_memory_usage()
        cpu_usage = self.resource_monitor.get_cpu_usage()
        
        # Determine optimal model based on resources
        optimal_model = self._select_optimal_model(memory_usage, cpu_usage)
        
        if optimal_model and optimal_model != self.current_model:
            return self.switch_model(optimal_model, "auto_load_balancing")
        
        return False
    
    def _select_optimal_model(self, memory_usage: Dict[str, Any], cpu_usage: Dict[str, Any]) -> Optional[str]:
        """
        Select optimal model based on current resource usage
        
        Args:
            memory_usage: Current memory usage info
            cpu_usage: Current CPU usage info
            
        Returns:
            Name of optimal model or None
        """
        available_memory_mb = memory_usage['available_mb']
        cpu_percent = cpu_usage['percent_used']
        
        # Get all models sorted by memory requirement (ascending)
        all_models = [(name, info) for name, info in self.registered_models.items()]
        all_models.sort(key=lambda x: x[1]['memory_requirement'])
        
        # If system is under high resource pressure, prefer lighter models
        if cpu_percent > 80 or available_memory_mb < 2000:  # High resource pressure
            # Try to find the lightest model that might work
            for name, info in all_models:
                if info['performance_tier'] in ['lightweight', 'balanced']:
                    return name
            # If no lightweight models, return the lightest available
            return all_models[0][0] if all_models else None
        
        # Filter models that can fit in available memory (with some buffer)
        suitable_models = []
        memory_buffer = 500  # 500MB buffer
        for name, info in all_models:
            if info['memory_requirement'] <= (available_memory_mb + memory_buffer):
                suitable_models.append((name, info))
        
        if not suitable_models:
            # If no models fit perfectly, choose the lightest one
            logger.warning("No models fit in available memory, choosing lightest model")
            return all_models[0][0] if all_models else None
        
        # Select model based on resource pressure
        if cpu_percent < 50 and available_memory_mb > 6000:  # Low resource pressure
            # Choose high-quality model if available
            quality_models = [(name, info) for name, info in suitable_models 
                             if info['performance_tier'] in ['high_quality', 'fast']]
            if quality_models:
                # Choose the highest quality that fits
                return max(quality_models, key=lambda x: x[1]['memory_requirement'])[0]
        
        # Medium resource pressure - choose balanced model
        balanced_models = [(name, info) for name, info in suitable_models 
                          if info['performance_tier'] == 'balanced']
        if balanced_models:
            return balanced_models[0][0]
        
        # Fallback to any suitable model
        return suitable_models[0][0]
    
    def record_model_performance(self, model_name: str, response_time: float, quality_score: float):
        """
        Record performance data for a model
        
        Args:
            model_name: Name of the model
            response_time: Response time in seconds
            quality_score: Quality score (0.0 to 1.0)
        """
        if model_name not in self.model_performance:
            logger.warning(f"Model {model_name} not registered for performance tracking")
            return
        
        perf_data = self.model_performance[model_name]
        perf_data['response_times'].append(response_time)
        perf_data['quality_scores'].append(quality_score)
        
        # Keep only recent data (last 100 measurements)
        if len(perf_data['response_times']) > 100:
            perf_data['response_times'] = perf_data['response_times'][-100:]
            perf_data['quality_scores'] = perf_data['quality_scores'][-100:]
    
    def get_model_performance_data(self) -> Dict[str, Dict[str, Any]]:
        """
        Get performance data for all models
        
        Returns:
            Dictionary with performance data per model
        """
        performance_summary = {}
        
        for model_name, perf_data in self.model_performance.items():
            if perf_data['response_times']:
                performance_summary[model_name] = {
                    'average_response_time': statistics.mean(perf_data['response_times']),
                    'min_response_time': min(perf_data['response_times']),
                    'max_response_time': max(perf_data['response_times']),
                    'average_quality_score': statistics.mean(perf_data['quality_scores']) if perf_data['quality_scores'] else 0.0,
                    'usage_count': perf_data['usage_count'],
                    'last_used': perf_data['last_used'],
                    'data_points': len(perf_data['response_times'])
                }
            else:
                performance_summary[model_name] = {
                    'average_response_time': 0.0,
                    'min_response_time': 0.0,
                    'max_response_time': 0.0,
                    'average_quality_score': 0.0,
                    'usage_count': perf_data['usage_count'],
                    'last_used': perf_data['last_used'],
                    'data_points': 0
                }
        
        return performance_summary
    
    def recommend_model(self, target_response_time: float = 10.0, min_quality: float = 0.7) -> Optional[str]:
        """
        Recommend best model based on performance criteria
        
        Args:
            target_response_time: Target response time in seconds
            min_quality: Minimum quality score required
            
        Returns:
            Name of recommended model or None
        """
        performance_data = self.get_model_performance_data()
        
        # Filter models that meet criteria
        suitable_models = []
        for model_name, perf in performance_data.items():
            if (perf['data_points'] > 0 and 
                perf['average_response_time'] <= target_response_time and
                perf['average_quality_score'] >= min_quality):
                suitable_models.append((model_name, perf))
        
        if not suitable_models:
            logger.warning("No models meet the specified criteria")
            return None
        
        # Choose model with best quality among suitable ones
        best_model = max(suitable_models, key=lambda x: x[1]['average_quality_score'])
        return best_model[0]
    
    def get_switch_history(self) -> List[Dict[str, Any]]:
        """Get history of model switches"""
        return self.switch_history.copy()
    
    def get_model_recommendations(self) -> Dict[str, str]:
        """
        Get recommendations for model usage
        
        Returns:
            Dictionary with recommendations
        """
        recommendations = {}
        performance_data = self.get_model_performance_data()
        
        for model_name, perf in performance_data.items():
            if perf['data_points'] == 0:
                recommendations[model_name] = "No performance data available"
                continue
            
            model_info = self.registered_models[model_name]
            
            # Analyze performance
            if perf['average_response_time'] > 10.0:
                recommendations[model_name] = "Slow response times - consider for low-priority tasks only"
            elif perf['average_response_time'] < 3.0 and perf['average_quality_score'] > 0.8:
                recommendations[model_name] = "Excellent performance - recommended for production use"
            elif perf['average_quality_score'] < 0.6:
                recommendations[model_name] = "Low quality scores - needs improvement or replacement"
            elif model_info['performance_tier'] == 'lightweight' and perf['average_response_time'] < 5.0:
                recommendations[model_name] = "Good lightweight option for resource-constrained scenarios"
            else:
                recommendations[model_name] = "Balanced performance - suitable for general use"
        
        return recommendations
    
    def optimize_model_selection(self) -> Dict[str, Any]:
        """
        Analyze current model selection and suggest optimizations
        
        Returns:
            Dictionary with optimization suggestions
        """
        performance_data = self.get_model_performance_data()
        current_model = self.get_current_model()
        
        optimization = {
            'current_model': current_model,
            'suggestions': [],
            'alternative_models': []
        }
        
        if not current_model or current_model not in performance_data:
            optimization['suggestions'].append("No current model or performance data available")
            return optimization
        
        current_perf = performance_data[current_model]
        
        # Check if current model is performing well
        if current_perf['data_points'] > 0:
            if current_perf['average_response_time'] > 10.0:
                optimization['suggestions'].append("Current model is slow - consider switching to faster alternative")
                
                # Find faster alternatives
                for model_name, perf in performance_data.items():
                    if (model_name != current_model and 
                        perf['data_points'] > 0 and
                        perf['average_response_time'] < current_perf['average_response_time']):
                        optimization['alternative_models'].append({
                            'name': model_name,
                            'reason': f"Faster by {current_perf['average_response_time'] - perf['average_response_time']:.1f}s"
                        })
            
            if current_perf['average_quality_score'] < 0.7:
                optimization['suggestions'].append("Current model has low quality - consider higher quality alternative")
                
                # Find higher quality alternatives
                for model_name, perf in performance_data.items():
                    if (model_name != current_model and 
                        perf['data_points'] > 0 and
                        perf['average_quality_score'] > current_perf['average_quality_score']):
                        optimization['alternative_models'].append({
                            'name': model_name,
                            'reason': f"Higher quality by {perf['average_quality_score'] - current_perf['average_quality_score']:.2f}"
                        })
        
        if not optimization['suggestions']:
            optimization['suggestions'].append("Current model performance is satisfactory")
        
        return optimization