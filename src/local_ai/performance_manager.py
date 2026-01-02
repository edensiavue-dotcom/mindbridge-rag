"""
Performance Manager
Monitors and optimizes system performance for local AI operations
"""
import time
import logging
import statistics
import threading
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from collections import deque

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PerformanceManager:
    """
    Performance Manager for monitoring and optimizing local AI performance
    """
    
    def __init__(self):
        """Initialize Performance Manager"""
        self.response_time_limit = 10.0  # Default 10 second limit
        self.response_times = deque(maxlen=1000)  # Keep last 1000 response times
        self.performance_history = []
        self.optimization_callback = None
        self.alert_handler = None
        self.resource_monitor = None
        self.model_switcher = None
        self.auto_optimization_enabled = False
        
        # Performance tracking
        self.total_requests = 0
        self.slow_request_count = 0
        self.optimization_actions = []
        
        # Thread safety
        self.lock = threading.Lock()
        
        logger.info("PerformanceManager initialized")
    
    def record_response_time(self, response_time: float):
        """
        Record a response time measurement
        
        Args:
            response_time: Response time in seconds
        """
        with self.lock:
            self.response_times.append(response_time)
            self.total_requests += 1
            
            # Record in history with timestamp
            self.performance_history.append({
                'response_time': response_time,
                'timestamp': datetime.now()
            })
            
            # Check if response time exceeds limit
            if response_time > self.response_time_limit:
                self.slow_request_count += 1
                
                # Trigger alert if handler is set
                if self.alert_handler:
                    alert_data = {
                        'response_time': response_time,
                        'limit': self.response_time_limit,
                        'timestamp': datetime.now(),
                        'alert_type': 'slow_response'
                    }
                    self.alert_handler(alert_data)
                
                # Check if optimization is needed
                self._check_optimization_triggers()
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Get current performance metrics
        
        Returns:
            Dictionary with performance metrics
        """
        with self.lock:
            if not self.response_times:
                return {
                    'total_requests': 0,
                    'average_response_time': 0.0,
                    'max_response_time': 0.0,
                    'min_response_time': 0.0,
                    'slow_request_rate': 0.0
                }
            
            times = list(self.response_times)
            
            return {
                'total_requests': self.total_requests,
                'average_response_time': statistics.mean(times),
                'max_response_time': max(times),
                'min_response_time': min(times),
                'median_response_time': statistics.median(times),
                'slow_request_count': self.slow_request_count,
                'slow_request_rate': self.slow_request_count / self.total_requests if self.total_requests > 0 else 0.0,
                'recent_average': statistics.mean(times[-10:]) if len(times) >= 10 else statistics.mean(times)
            }
    
    def set_response_time_limit(self, limit: float):
        """Set response time limit in seconds"""
        self.response_time_limit = max(0.1, limit)  # Minimum 0.1 seconds
        logger.info(f"Response time limit set to {self.response_time_limit}s")
    
    def is_within_time_limit(self, response_time: float) -> bool:
        """Check if response time is within limit"""
        return response_time <= self.response_time_limit
    
    def set_optimization_callback(self, callback: Callable[[str], None]):
        """Set callback function for optimization triggers"""
        self.optimization_callback = callback
        logger.info("Optimization callback set")
    
    def set_alert_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """Set handler function for performance alerts"""
        self.alert_handler = handler
        logger.info("Performance alert handler set")
    
    def _check_optimization_triggers(self):
        """Check if optimization should be triggered"""
        # Check recent performance
        recent_times = list(self.response_times)[-5:]  # Last 5 requests
        if len(recent_times) >= 5:
            recent_avg = statistics.mean(recent_times)
            
            # Trigger optimization if recent average exceeds limit
            if recent_avg > self.response_time_limit:
                reason = f"Recent average response time ({recent_avg:.2f}s) exceeds limit ({self.response_time_limit}s)"
                
                # Trigger callback if set
                if self.optimization_callback:
                    self.optimization_callback(reason)
                
                # Trigger automatic optimization if enabled
                if self.auto_optimization_enabled:
                    self.optimize_performance()
                
                logger.warning(f"Performance optimization triggered: {reason}")
    
    def get_performance_history(self) -> List[Dict[str, Any]]:
        """Get performance history"""
        with self.lock:
            return self.performance_history.copy()
    
    def monitor_response_time(self, func):
        """
        Decorator to monitor response time of a function
        
        Args:
            func: Function to monitor
            
        Returns:
            Decorated function
        """
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                end_time = time.time()
                response_time = end_time - start_time
                self.record_response_time(response_time)
        
        return wrapper
    
    def set_resource_monitor(self, resource_monitor):
        """Set resource monitor for integrated monitoring"""
        self.resource_monitor = resource_monitor
        logger.info("Resource monitor integrated")
    
    def set_model_switcher(self, model_switcher):
        """Set model switcher for automatic optimization"""
        self.model_switcher = model_switcher
        logger.info("Model switcher integrated")
    
    def enable_auto_optimization(self):
        """Enable automatic performance optimization"""
        self.auto_optimization_enabled = True
        logger.info("Auto-optimization enabled")
    
    def disable_auto_optimization(self):
        """Disable automatic performance optimization"""
        self.auto_optimization_enabled = False
        logger.info("Auto-optimization disabled")
    
    def get_comprehensive_metrics(self) -> Dict[str, Any]:
        """
        Get comprehensive metrics including performance and resources
        
        Returns:
            Dictionary with comprehensive metrics
        """
        metrics = {
            'performance': self.get_performance_metrics(),
            'timestamp': datetime.now()
        }
        
        # Add resource metrics if available
        if self.resource_monitor:
            metrics['resources'] = {
                'memory': self.resource_monitor.get_memory_usage(),
                'cpu': self.resource_monitor.get_cpu_usage()
            }
        
        # Add optimization recommendations
        metrics['recommendations'] = self._generate_recommendations()
        
        return metrics
    
    def _generate_recommendations(self) -> List[str]:
        """Generate performance optimization recommendations"""
        recommendations = []
        
        if not self.response_times:
            return recommendations
        
        metrics = self.get_performance_metrics()
        
        # Check average response time
        if metrics['average_response_time'] > self.response_time_limit * 0.8:
            recommendations.append("Consider switching to a lighter model for better performance")
        
        # Check slow request rate
        if metrics['slow_request_rate'] > 0.2:  # More than 20% slow requests
            recommendations.append("High slow request rate detected - optimize model or increase resources")
        
        # Check recent performance trend
        if len(self.response_times) >= 10:
            recent_avg = statistics.mean(list(self.response_times)[-10:])
            overall_avg = metrics['average_response_time']
            
            if recent_avg > overall_avg * 1.2:  # Recent performance 20% worse
                recommendations.append("Performance degradation detected - check system resources")
        
        return recommendations
    
    def optimize_performance(self):
        """Trigger performance optimization"""
        if not self.auto_optimization_enabled:
            logger.info("Auto-optimization disabled, skipping optimization")
            return
        
        optimization_action = {
            'timestamp': datetime.now(),
            'trigger': 'manual',
            'actions_taken': []
        }
        
        # Get current metrics
        metrics = self.get_performance_metrics()
        
        # Try model switching if available
        if self.model_switcher and metrics['average_response_time'] > self.response_time_limit:
            try:
                # Switch to lighter model
                current_model = self.model_switcher.get_current_model()
                if self.model_switcher.auto_switch_on_load():
                    new_model = self.model_switcher.get_current_model()
                    if new_model != current_model:
                        optimization_action['actions_taken'].append(f"Switched from {current_model} to {new_model}")
                        logger.info(f"Performance optimization: switched to {new_model}")
            except Exception as e:
                logger.error(f"Model switching failed during optimization: {e}")
        
        # Record optimization action
        self.optimization_actions.append(optimization_action)
        
        return optimization_action
    
    def get_optimization_actions(self) -> List[Dict[str, Any]]:
        """Get history of optimization actions"""
        return self.optimization_actions.copy()
    
    def is_performance_degraded(self) -> bool:
        """Check if performance is currently degraded"""
        if len(self.response_times) < 3:  # Need at least 3 data points
            return False
        
        recent_times = list(self.response_times)[-3:]  # Last 3 requests
        recent_avg = statistics.mean(recent_times)
        
        # Performance is degraded if recent average exceeds limit
        return recent_avg > self.response_time_limit
    
    def reset_metrics(self):
        """Reset all performance metrics"""
        with self.lock:
            self.response_times.clear()
            self.performance_history.clear()
            self.total_requests = 0
            self.slow_request_count = 0
            self.optimization_actions.clear()
        
        logger.info("Performance metrics reset")
    
    def get_performance_summary(self) -> str:
        """Get human-readable performance summary"""
        metrics = self.get_performance_metrics()
        
        if metrics['total_requests'] == 0:
            return "No performance data available"
        
        summary = f"""Performance Summary:
- Total Requests: {metrics['total_requests']}
- Average Response Time: {metrics['average_response_time']:.2f}s
- Response Time Limit: {self.response_time_limit}s
- Slow Request Rate: {metrics['slow_request_rate']:.1%}
- Recent Performance: {metrics['recent_average']:.2f}s
"""
        
        if self.is_performance_degraded():
            summary += "\n⚠️  Performance degradation detected!"
        
        return summary