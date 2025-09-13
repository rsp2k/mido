"""
MCPlaywright-style Python Testing Framework for Mido
====================================================

A comprehensive testing framework inspired by MCPlaywright patterns:
- Beautiful gruvbox-themed HTML reports  
- CLI script testing with mocking
- Performance benchmarking and regression tracking
- Property-based testing with Hypothesis
- Backend integration testing
- Coverage reporting and analytics
- SQLite-based test history tracking

Usage:
    from testing_framework import TestRunner, BrowserTestReporter
    
    reporter = BrowserTestReporter("cli_script_test")
    runner = TestRunner(reporter)
    result = await runner.run_test_suite()
"""

__version__ = "1.0.0"
__author__ = "Mido Testing Team"

from .core.test_runner import TestRunner
from .reporters.browser_reporter import BrowserTestReporter
from .reporters.terminal_reporter import TerminalReporter
from .utilities.quality_metrics import QualityMetrics
from .utilities.database_manager import DatabaseManager

__all__ = [
    "TestRunner",
    "BrowserTestReporter", 
    "TerminalReporter",
    "QualityMetrics",
    "DatabaseManager"
]