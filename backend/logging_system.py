"""
Comprehensive logging system for agent debugging and monitoring.
Tracks all agent inputs, outputs, execution times, and token usage.
Windows-compatible (no emoji characters).
"""

import logging
import time
import json
import sys
from datetime import datetime
from typing import Any, Optional, Dict
from functools import wraps


class AgentLogger:
    """Logger for agent execution tracking and debugging."""
    
    def __init__(self, name: str = "research-agent", log_level: str = "INFO"):
        """
        Initialize agent logger.
        
        Args:
            name: Logger name
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        """
        self.name = name
        self.logs = []
        self.execution_times = {}
        
        # Configure logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, log_level))
        
        # Clear existing handlers to avoid duplicates
        self.logger.handlers.clear()
        
        # Console handler with UTF-8 encoding
        try:
            console_handler = logging.StreamHandler(sys.stdout)
            # Try to set UTF-8 encoding on Windows console
            if hasattr(sys.stdout, 'reconfigure'):
                try:
                    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
                except Exception:
                    pass
        except Exception:
            console_handler = logging.StreamHandler()
        
        console_handler.setLevel(getattr(logging, log_level))
        
        # Formatter with timestamp and level
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        
        # File handler with UTF-8 encoding
        try:
            file_handler = logging.FileHandler(".logs/agent_debug.log", encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        except Exception as e:
            self.logger.warning(f"Could not create file handler: {e}")
        
        self.logger.addHandler(console_handler)
    
    def log_agent_start(self, agent_name: str, input_data: Dict[str, Any]) -> None:
        """Log when an agent starts processing."""
        message = f"[START] [{agent_name}] Starting execution"
        self.logger.info(message)
        self.logger.debug(f"Input data: {self._truncate(input_data)}")
        self._record_log("start", agent_name, input_data)
    
    def log_agent_end(self, agent_name: str, output_data: Dict[str, Any], duration: float) -> None:
        """Log when an agent completes processing."""
        message = f"[OK] [{agent_name}] Completed in {duration:.2f}s"
        self.logger.info(message)
        self.logger.debug(f"Output data: {self._truncate(output_data)}")
        self._record_log("end", agent_name, {"duration": duration, "output": output_data})
        self.execution_times[agent_name] = duration
    
    def log_cache_hit(self, cache_type: str, key: str) -> None:
        """Log when cache is hit."""
        message = f"[CACHE HIT] {cache_type}"
        self.logger.info(message)
        self._record_log("cache_hit", cache_type, {"key": key})
    
    def log_cache_miss(self, cache_type: str, key: str) -> None:
        """Log when cache is missed."""
        message = f"[CACHE MISS] {cache_type}"
        self.logger.info(message)
        self._record_log("cache_miss", cache_type, {"key": key})
    
    def log_api_call(self, model: str, tokens_in: int, tokens_out: int, cost: float) -> None:
        """Log API call with token and cost information."""
        message = f"[API] {model} | In: {tokens_in} tokens | Out: {tokens_out} tokens | Cost: ${cost:.6f}"
        self.logger.info(message)
        self._record_log("api_call", model, {
            "input_tokens": tokens_in,
            "output_tokens": tokens_out,
            "cost": cost
        })
    
    def log_search_results(self, search_type: str, count: int, query: str) -> None:
        """Log search results."""
        message = f"[SEARCH] [{search_type}] Found {count} results for: {query[:50]}..."
        self.logger.info(message)
        self._record_log("search", search_type, {"count": count, "query": query})
    
    def log_error(self, agent_name: str, error: Exception, context: Optional[Dict] = None) -> None:
        """Log errors with context."""
        message = f"[ERROR] [{agent_name}] Error: {str(error)}"
        self.logger.error(message)
        if context:
            self.logger.error(f"Context: {context}")
        self._record_log("error", agent_name, {"error": str(error), "context": context})
    
    def log_validation(self, validation_type: str, result: bool, message: str) -> None:
        """Log validation results."""
        symbol = "[OK]" if result else "[WARN]"
        log_message = f"{symbol} [VALIDATION] {validation_type}: {message}"
        level = "info" if result else "warning"
        getattr(self.logger, level)(log_message)
        self._record_log("validation", validation_type, {"result": result, "message": message})
    
    def log_query_blocked(self, query: str, reason: str) -> None:
        """Log blocked queries."""
        message = f"[BLOCKED] [GUARDRAILS] Query blocked: {reason}"
        self.logger.warning(message)
        self.logger.debug(f"Query: {query}")
        self._record_log("query_blocked", "guardrails", {"query": query, "reason": reason})
    
    def _truncate(self, data: Any, max_len: int = 200) -> str:
        """Truncate data for logging."""
        str_data = str(data)
        if len(str_data) > max_len:
            return str_data[:max_len] + "..."
        return str_data
    
    def _record_log(self, log_type: str, component: str, data: Any) -> None:
        """Record log entry."""
        self.logs.append({
            "timestamp": datetime.now().isoformat(),
            "type": log_type,
            "component": component,
            "data": data
        })
    
    def get_logs(self, component: Optional[str] = None, log_type: Optional[str] = None) -> list:
        """Get logs with optional filtering."""
        filtered = self.logs
        
        if component:
            filtered = [l for l in filtered if l["component"] == component]
        
        if log_type:
            filtered = [l for l in filtered if l["type"] == log_type]
        
        return filtered
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of execution times."""
        total_time = sum(self.execution_times.values())
        
        return {
            "total_execution_time": total_time,
            "agent_times": self.execution_times,
            "total_logs": len(self.logs),
            "log_types": {
                "cache_hits": len([l for l in self.logs if l["type"] == "cache_hit"]),
                "cache_misses": len([l for l in self.logs if l["type"] == "cache_miss"]),
                "api_calls": len([l for l in self.logs if l["type"] == "api_call"]),
                "errors": len([l for l in self.logs if l["type"] == "error"]),
                "searches": len([l for l in self.logs if l["type"] == "search"]),
            }
        }
    
    def print_summary(self) -> None:
        """Print execution summary."""
        summary = self.get_execution_summary()
        
        self.logger.info("=" * 60)
        self.logger.info("[SUMMARY] EXECUTION SUMMARY")
        self.logger.info("=" * 60)
        self.logger.info(f"Total Execution Time: {summary['total_execution_time']:.2f}s")
        self.logger.info("\nAgent Execution Times:")
        for agent, time_val in summary['agent_times'].items():
            self.logger.info(f"  - {agent}: {time_val:.2f}s")
        
        self.logger.info("\nLog Summary:")
        for log_type, count in summary['log_types'].items():
            self.logger.info(f"  - {log_type}: {count}")
        self.logger.info("=" * 60)
    
    def export_logs(self, filename: str = "agent_logs.json") -> str:
        """Export logs to JSON file."""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    "exported_at": datetime.now().isoformat(),
                    "summary": self.get_execution_summary(),
                    "logs": self.logs
                }, f, indent=2, ensure_ascii=True)
            self.logger.info(f"[INFO] Logs exported to {filename}")
            return filename
        except Exception as e:
            self.logger.error(f"Failed to export logs: {e}")
            return ""


class LoggingDecorator:
    """Decorator for automatic agent logging."""
    
    def __init__(self, logger: AgentLogger):
        """Initialize decorator with logger instance."""
        self.logger = logger
    
    def log_agent_execution(self, agent_name: str):
        """Decorator for logging agent execution."""
        def decorator(func):
            @wraps(func)
            def wrapper(state: Dict[str, Any]) -> Dict[str, Any]:
                start_time = time.time()
                
                try:
                    # Log start
                    self.logger.log_agent_start(agent_name, state)
                    
                    # Execute agent
                    result = func(state)
                    
                    # Log completion
                    duration = time.time() - start_time
                    self.logger.log_agent_end(agent_name, result, duration)
                    
                    return result
                
                except Exception as e:
                    duration = time.time() - start_time
                    self.logger.log_error(agent_name, e, {"state": state})
                    raise
            
            return wrapper
        return decorator


# Global logger instance
_logger_instance: Optional[AgentLogger] = None


def get_logger(log_level: str = "INFO") -> AgentLogger:
    """Get or create global logger instance."""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = AgentLogger(log_level=log_level)
    return _logger_instance
