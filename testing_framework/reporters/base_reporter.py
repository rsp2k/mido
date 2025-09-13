"""
Abstract Base Reporter for MCPlaywright-style Testing
=====================================================

Base interface for all test reporters with common functionality.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
import time
import json


class BaseReporter(ABC):
    """Abstract base for all test reporters with common functionality."""
    
    def __init__(self, test_name: str):
        self.test_name = test_name
        self.start_time = time.time()
        self.timestamp = datetime.now().isoformat()
        self.data = {
            "test_name": test_name,
            "timestamp": self.timestamp,
            "start_time": self.start_time,
            "inputs": {},
            "processing_steps": [],
            "outputs": {},
            "quality_metrics": {},
            "assertions": [],
            "errors": []
        }
    
    def log_input(self, key: str, value: Any, description: Optional[str] = None):
        """Log test input data."""
        self.data["inputs"][key] = {
            "value": value,
            "description": description,
            "logged_at": time.time()
        }
    
    def log_processing_step(self, step: str, details: Optional[Dict[str, Any]] = None):
        """Log a processing step during test execution."""
        self.data["processing_steps"].append({
            "step": step,
            "details": details or {},
            "timestamp": time.time(),
            "relative_time": time.time() - self.start_time
        })
    
    def add_output(self, key: str, value: Any, description: Optional[str] = None):
        """Add test output data."""
        self.data["outputs"][key] = {
            "value": value,
            "description": description,
            "logged_at": time.time()
        }
    
    def add_quality_metric(self, metric_name: str, score: float, description: str):
        """Add quality assessment metric."""
        self.data["quality_metrics"][metric_name] = {
            "score": score,
            "description": description,
            "max_score": 10.0,
            "percentage": (score / 10.0) * 100
        }
    
    def log_assertion(self, description: str, passed: bool, expected: Any = None, 
                     actual: Any = None, details: Optional[Dict] = None):
        """Log test assertion result."""
        self.data["assertions"].append({
            "description": description,
            "passed": passed,
            "expected": expected,
            "actual": actual,
            "details": details or {},
            "timestamp": time.time()
        })
    
    def log_error(self, error: Exception, context: Optional[str] = None):
        """Log error that occurred during testing."""
        self.data["errors"].append({
            "error_type": type(error).__name__,
            "error_message": str(error),
            "context": context,
            "timestamp": time.time()
        })
    
    def log_test_start(self, test_name: str, description: str):
        """Log the start of a test."""
        self.log_processing_step(f"🚀 Started test: {test_name}", {
            "description": description,
            "test_type": "main"
        })
    
    def log_test_end(self, success: bool, summary: Optional[str] = None):
        """Log the end of a test."""
        status = "✅ PASSED" if success else "❌ FAILED"
        self.log_processing_step(f"{status}: Test completed", {
            "success": success,
            "summary": summary,
            "duration": time.time() - self.start_time
        })
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get summary statistics for the test."""
        total_assertions = len(self.data["assertions"])
        passed_assertions = sum(1 for a in self.data["assertions"] if a["passed"])
        
        return {
            "total_assertions": total_assertions,
            "passed_assertions": passed_assertions,
            "failed_assertions": total_assertions - passed_assertions,
            "success_rate": (passed_assertions / total_assertions * 100) if total_assertions > 0 else 0,
            "total_errors": len(self.data["errors"]),
            "duration": time.time() - self.start_time,
            "processing_steps": len(self.data["processing_steps"])
        }
    
    @abstractmethod
    async def finalize(self, output_path: Optional[str] = None) -> Dict[str, Any]:
        """Generate final test report - must be implemented by concrete classes."""
        pass