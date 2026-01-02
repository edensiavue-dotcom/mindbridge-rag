"""
Resource Monitor
Monitors system resources (CPU, memory) for local AI operations
"""
import time
import logging
import threading
import psutil
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from collections import deque

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ResourceMonitor:
    """
    Resource Monitor for tracking CPU and memory usage
    """
    
    def __init__(self):
        """Initialize Resource Monitor"""
        self.memory_limit_mb = 8000  # Default 8GB limit
        self.cpu_limit_percent = 80  # Default 80% CPU limit
        self.alert_handler = None
        
        # Resource history
        self.resource_history = deque(maxlen=1000)  # Keep last 1000 measurements
        
        # Monitoring thread
        self.monitoring_thread = None
        self.monitoring_active = False
        self.monitoring_interval = 1.0  # Default 1 second interval
        
        # Thread safety
        self.lock = threading.Lock()
        
        logger.info("ResourceMonitor initialized")
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """
        Get current memory usage
        
        Returns:
            Dictionary with memory usage information
        """
        try:
            memory = psutil.virtual_memory()
            
            return {
                'used_mb': memory.used / (1024 * 1024),  # Convert to MB
                'available_mb': memory.available / (1024 * 1024),
                'total_mb': memory.total / (1024 * 1024),
                'percent_used': memory.percent
            }
        except Exception as e:
            logger.error(f"Failed to get memory usage: {e}")
            return {
                'used_mb': 0,
                'available_mb': 0,
                'total_mb': 0,
                'percent_used': 0
            }
    
    def get_cpu_usage(self) -> Dict[str, Any]:
        """
        Get current CPU usage
        
        Returns:
            Dictionary with CPU usage information
        """
        try:
            # Get CPU usage over a short interval for accuracy
            cpu_percent = psutil.cpu_percent(interval=0.1)
            cpu_count = psutil.cpu_count()
            
            return {
                'percent_used': cpu_percent,
                'core_count': cpu_count,
                'load_average': psutil.getloadavg()[0] if hasattr(psutil, 'getloadavg') else 0.0
            }
        except Exception as e:
            logger.error(f"Failed to get CPU usage: {e}")
            return {
                'percent_used': 0,
                'core_count': 1,
                'load_average': 0.0
            }
    
    def set_memory_limit(self, limit_mb: int):
        """Set memory usage limit in MB"""
        self.memory_limit_mb = max(1000, limit_mb)  # Minimum 1GB
        logger.info(f"Memory limit set to {self.memory_limit_mb}MB")
    
    def set_cpu_limit(self, limit_percent: float):
        """Set CPU usage limit as percentage"""
        self.cpu_limit_percent = max(10, min(100, limit_percent))  # Between 10% and 100%
        logger.info(f"CPU limit set to {self.cpu_limit_percent}%")
    
    def is_within_memory_limit(self, memory_usage_mb: float) -> bool:
        """Check if memory usage is within limit"""
        return memory_usage_mb <= self.memory_limit_mb
    
    def is_within_cpu_limit(self, cpu_usage_percent: float) -> bool:
        """Check if CPU usage is within limit"""
        return cpu_usage_percent <= self.cpu_limit_percent
    
    def set_alert_handler(self, handler: Callable[[Dict[str, Any]], None]):
        """Set handler function for resource alerts"""
        self.alert_handler = handler
        logger.info("Resource alert handler set")
    
    def check_resource_limits(self):
        """Check current resource usage against limits and trigger alerts"""
        memory_usage = self.get_memory_usage()
        cpu_usage = self.get_cpu_usage()
        
        alerts = []
        
        # Check memory limit
        if not self.is_within_memory_limit(memory_usage['used_mb']):
            alert = {
                'type': 'memory_limit_exceeded',
                'current_usage_mb': memory_usage['used_mb'],
                'limit_mb': self.memory_limit_mb,
                'percent_used': memory_usage['percent_used'],
                'timestamp': datetime.now()
            }
            alerts.append(alert)
            logger.warning(f"Memory limit exceeded: {memory_usage['used_mb']:.0f}MB > {self.memory_limit_mb}MB")
        
        # Check CPU limit
        if not self.is_within_cpu_limit(cpu_usage['percent_used']):
            alert = {
                'type': 'cpu_limit_exceeded',
                'current_usage_percent': cpu_usage['percent_used'],
                'limit_percent': self.cpu_limit_percent,
                'core_count': cpu_usage.get('core_count', 1),  # Use get() with default
                'timestamp': datetime.now()
            }
            alerts.append(alert)
            logger.warning(f"CPU limit exceeded: {cpu_usage['percent_used']:.1f}% > {self.cpu_limit_percent}%")
        
        # Trigger alert handler if alerts exist
        if alerts and self.alert_handler:
            for alert in alerts:
                self.alert_handler(alert)
    
    def start_monitoring(self, interval: float = 1.0):
        """
        Start continuous resource monitoring
        
        Args:
            interval: Monitoring interval in seconds
        """
        if self.monitoring_active:
            logger.warning("Resource monitoring already active")
            return
        
        self.monitoring_interval = interval
        self.monitoring_active = True
        
        def monitoring_loop():
            while self.monitoring_active:
                try:
                    # Collect resource data
                    memory_usage = self.get_memory_usage()
                    cpu_usage = self.get_cpu_usage()
                    
                    # Store in history
                    with self.lock:
                        self.resource_history.append({
                            'timestamp': datetime.now(),
                            'memory_usage': memory_usage,
                            'cpu_usage': cpu_usage
                        })
                    
                    # Check limits
                    self.check_resource_limits()
                    
                    time.sleep(self.monitoring_interval)
                    
                except Exception as e:
                    logger.error(f"Error in resource monitoring loop: {e}")
                    time.sleep(self.monitoring_interval)
        
        self.monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        
        logger.info(f"Resource monitoring started with {interval}s interval")
    
    def stop_monitoring(self):
        """Stop continuous resource monitoring"""
        if not self.monitoring_active:
            logger.warning("Resource monitoring not active")
            return
        
        self.monitoring_active = False
        
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=2.0)
        
        logger.info("Resource monitoring stopped")
    
    def get_resource_history(self) -> List[Dict[str, Any]]:
        """Get resource usage history"""
        with self.lock:
            return list(self.resource_history)
    
    def get_resource_summary(self) -> Dict[str, Any]:
        """
        Get summary of current resource usage
        
        Returns:
            Dictionary with resource summary
        """
        memory_usage = self.get_memory_usage()
        cpu_usage = self.get_cpu_usage()
        
        return {
            'memory': {
                'current_usage_mb': memory_usage['used_mb'],
                'limit_mb': self.memory_limit_mb,
                'percent_of_limit': (memory_usage['used_mb'] / self.memory_limit_mb) * 100,
                'within_limit': self.is_within_memory_limit(memory_usage['used_mb']),
                'system_percent_used': memory_usage['percent_used']
            },
            'cpu': {
                'current_usage_percent': cpu_usage['percent_used'],
                'limit_percent': self.cpu_limit_percent,
                'within_limit': self.is_within_cpu_limit(cpu_usage['percent_used']),
                'core_count': cpu_usage['core_count']
            },
            'timestamp': datetime.now()
        }
    
    def get_resource_trends(self) -> Dict[str, Any]:
        """
        Analyze resource usage trends
        
        Returns:
            Dictionary with trend analysis
        """
        history = self.get_resource_history()
        
        if len(history) < 2:
            return {
                'memory_trend': 'insufficient_data',
                'cpu_trend': 'insufficient_data',
                'data_points': len(history)
            }
        
        # Analyze memory trend
        memory_values = [entry['memory_usage']['used_mb'] for entry in history]
        memory_trend = 'stable'
        
        if len(memory_values) >= 5:
            recent_avg = sum(memory_values[-5:]) / 5
            older_avg = sum(memory_values[-10:-5]) / 5 if len(memory_values) >= 10 else sum(memory_values[:-5]) / len(memory_values[:-5])
            
            if recent_avg > older_avg * 1.1:  # 10% increase
                memory_trend = 'increasing'
            elif recent_avg < older_avg * 0.9:  # 10% decrease
                memory_trend = 'decreasing'
        
        # Analyze CPU trend
        cpu_values = [entry['cpu_usage']['percent_used'] for entry in history]
        cpu_trend = 'stable'
        
        if len(cpu_values) >= 5:
            recent_avg = sum(cpu_values[-5:]) / 5
            older_avg = sum(cpu_values[-10:-5]) / 5 if len(cpu_values) >= 10 else sum(cpu_values[:-5]) / len(cpu_values[:-5])
            
            if recent_avg > older_avg * 1.1:  # 10% increase
                cpu_trend = 'increasing'
            elif recent_avg < older_avg * 0.9:  # 10% decrease
                cpu_trend = 'decreasing'
        
        return {
            'memory_trend': memory_trend,
            'cpu_trend': cpu_trend,
            'data_points': len(history),
            'memory_current': memory_values[-1] if memory_values else 0,
            'cpu_current': cpu_values[-1] if cpu_values else 0
        }
    
    def predict_resource_exhaustion(self) -> Dict[str, Any]:
        """
        Predict when resources might be exhausted based on current trends
        
        Returns:
            Dictionary with predictions
        """
        trends = self.get_resource_trends()
        
        predictions = {
            'memory_exhaustion_risk': 'low',
            'cpu_exhaustion_risk': 'low',
            'recommendations': []
        }
        
        current_summary = self.get_resource_summary()
        
        # Memory exhaustion prediction
        memory_percent_of_limit = current_summary['memory']['percent_of_limit']
        
        if memory_percent_of_limit > 90:
            predictions['memory_exhaustion_risk'] = 'critical'
            predictions['recommendations'].append("Memory usage critical - immediate action required")
        elif memory_percent_of_limit > 75:
            predictions['memory_exhaustion_risk'] = 'high'
            predictions['recommendations'].append("Memory usage high - consider switching to lighter model")
        elif memory_percent_of_limit > 60 and trends['memory_trend'] == 'increasing':
            predictions['memory_exhaustion_risk'] = 'medium'
            predictions['recommendations'].append("Memory usage increasing - monitor closely")
        
        # CPU exhaustion prediction
        cpu_percent_of_limit = (current_summary['cpu']['current_usage_percent'] / current_summary['cpu']['limit_percent']) * 100
        
        if cpu_percent_of_limit > 90:
            predictions['cpu_exhaustion_risk'] = 'critical'
            predictions['recommendations'].append("CPU usage critical - reduce load immediately")
        elif cpu_percent_of_limit > 75:
            predictions['cpu_exhaustion_risk'] = 'high'
            predictions['recommendations'].append("CPU usage high - optimize processing")
        elif cpu_percent_of_limit > 60 and trends['cpu_trend'] == 'increasing':
            predictions['cpu_exhaustion_risk'] = 'medium'
            predictions['recommendations'].append("CPU usage increasing - monitor performance")
        
        return predictions
    
    def reset_history(self):
        """Reset resource usage history"""
        with self.lock:
            self.resource_history.clear()
        
        logger.info("Resource usage history reset")
    
    def monitor_resources(self):
        """Monitor resources and return current status"""
        return {
            'memory': self.get_memory_usage(),
            'cpu': self.get_cpu_usage(),
            'timestamp': datetime.now()
        }
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get general system information"""
        try:
            return {
                'cpu_count': psutil.cpu_count(),
                'cpu_freq': psutil.cpu_freq()._asdict() if psutil.cpu_freq() else None,
                'memory_total_gb': psutil.virtual_memory().total / (1024**3),
                'disk_usage': psutil.disk_usage('/')._asdict(),
                'boot_time': datetime.fromtimestamp(psutil.boot_time()),
                'platform': psutil.WINDOWS if hasattr(psutil, 'WINDOWS') else 'unix'
            }
        except Exception as e:
            logger.error(f"Failed to get system info: {e}")
            return {}