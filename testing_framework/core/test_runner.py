"""
MCPlaywright-style Test Runner
==============================

Main test execution engine with parallel execution, quality metrics,
and comprehensive error handling.
"""

import asyncio
import time
import concurrent.futures
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path
import sys
import traceback

from ..reporters.base_reporter import BaseReporter
from ..utilities.quality_metrics import QualityMetrics
from ..utilities.database_manager import DatabaseManager


class TestRunner:
    """Main test execution engine with MCPlaywright-style features."""
    
    def __init__(self, reporter: BaseReporter, config: Optional[Dict[str, Any]] = None):
        self.reporter = reporter
        self.config = self._merge_with_defaults(config or {})
        self.quality_metrics = QualityMetrics()
        self.db_manager = DatabaseManager() if self.config.get('database_tracking') else None
        self.test_results = []
        
    def _merge_with_defaults(self, user_config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge user config with sensible defaults."""
        defaults = {
            'theme': 'gruvbox',
            'output_format': 'html',
            'parallel_execution': True,
            'max_workers': 4,
            'quality_threshold': 8.0,
            'auto_open_reports': False,
            'database_tracking': True,
            'verbose_output': True
        }
        return {**defaults, **user_config}
    
    async def run_test_safely(self, test_func: Callable, *args, **kwargs) -> Dict[str, Any]:
        """Execute test with comprehensive error handling and timing."""
        test_name = getattr(test_func, '__name__', 'unknown_test')
        start_time = time.time()
        
        try:
            # Execute the test function
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func(*args, **kwargs)
            else:
                result = test_func(*args, **kwargs)
                
            duration = time.time() - start_time
            
            # Log successful test execution
            self.reporter.log_processing_step(
                f"✅ Test '{test_name}' completed successfully",
                {
                    'duration': duration,
                    'result_type': type(result).__name__,
                    'success': True
                }
            )
            
            return {
                'success': True,
                'result': result,
                'duration': duration,
                'error': None,
                'test_name': test_name
            }
            
        except Exception as e:
            duration = time.time() - start_time
            error_details = {
                'error_type': type(e).__name__,
                'error_message': str(e),
                'traceback': traceback.format_exc(),
                'test_name': test_name,
                'duration': duration
            }
            
            self.reporter.log_error(e, f"Test function: {test_name}")
            
            return {
                'success': False,
                'result': None,
                'duration': duration,
                'error': error_details,
                'test_name': test_name
            }
    
    async def run_tests_parallel(self, test_functions: List[Callable], 
                                max_workers: Optional[int] = None) -> List[Dict[str, Any]]:
        """Execute multiple tests concurrently with proper coordination."""
        max_workers = max_workers or self.config.get('max_workers', 4)
        semaphore = asyncio.Semaphore(max_workers)
        
        async def run_single_test(test_func):
            async with semaphore:
                return await self.run_test_safely(test_func)
        
        # Create tasks for all test functions
        tasks = [run_single_test(test_func) for test_func in test_functions]
        
        # Execute all tests concurrently
        if self.config.get('verbose_output'):
            print(f"🚀 Running {len(tasks)} tests with {max_workers} workers...")
            
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process any exceptions that occurred during gather
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    'success': False,
                    'result': None,
                    'duration': 0.0,
                    'error': {
                        'error_type': type(result).__name__,
                        'error_message': str(result),
                        'test_name': f'test_{i}'
                    },
                    'test_name': f'test_{i}'
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    async def run_test_suite(self, test_functions: Optional[List[Callable]] = None) -> Dict[str, Any]:
        """Run complete test suite with quality assessment and reporting."""
        suite_start_time = time.time()
        
        # Use provided test functions or discover them
        if test_functions is None:
            test_functions = self._discover_test_functions()
        
        self.reporter.log_test_start(
            f"Test Suite Execution",
            f"Running {len(test_functions)} tests with MCPlaywright framework"
        )
        
        # Execute tests (parallel or sequential based on config)
        if self.config.get('parallel_execution') and len(test_functions) > 1:
            results = await self.run_tests_parallel(test_functions)
        else:
            results = []
            for test_func in test_functions:
                result = await self.run_test_safely(test_func)
                results.append(result)
        
        # Calculate suite metrics
        suite_duration = time.time() - suite_start_time
        total_tests = len(results)
        successful_tests = sum(1 for r in results if r['success'])
        failed_tests = total_tests - successful_tests
        success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Store results for quality assessment
        self.test_results = results
        
        # Add suite summary to reporter
        suite_summary = {
            'total_tests': total_tests,
            'successful_tests': successful_tests,
            'failed_tests': failed_tests,
            'success_rate': success_rate,
            'total_duration': suite_duration,
            'average_test_duration': suite_duration / total_tests if total_tests > 0 else 0
        }
        
        self.reporter.add_output('suite_summary', suite_summary)
        
        # Calculate quality scores
        quality_scores = self.quality_metrics.calculate_quality_scores({
            'test_results': results,
            'suite_summary': suite_summary,
            'assertions': [{'passed': r['success'], 'test_name': r['test_name']} for r in results]
        })
        
        for metric_name, score in quality_scores.items():
            self.reporter.add_quality_metric(metric_name, score, f"Assessment of {metric_name}")
        
        # Generate final report
        final_report = await self.reporter.finalize()
        
        # Register with database if enabled
        if self.db_manager:
            report_id = self.db_manager.register_test_report({
                'test_name': 'test_suite',
                'test_type': 'suite',
                'timestamp': time.time(),
                'duration': suite_duration,
                'success': success_rate > self.config.get('quality_threshold', 8.0) * 10,
                'quality_score': quality_scores.get('overall_quality', 0.0),
                'file_path': final_report.get('file_path', ''),
                'metadata': suite_summary
            })
            final_report['database_id'] = report_id
        
        # Print summary if verbose
        if self.config.get('verbose_output'):
            self._print_suite_summary(suite_summary, quality_scores)
        
        return final_report
    
    def _discover_test_functions(self) -> List[Callable]:
        """Auto-discover test functions in the current module."""
        # This would typically scan for test functions
        # For now, return empty list - will be populated by specific test implementations
        return []
    
    def _print_suite_summary(self, summary: Dict[str, Any], quality_scores: Dict[str, float]):
        """Print beautiful terminal summary in gruvbox style."""
        print("\n" + "=" * 60)
        print("🎯 MCPlaywright Test Suite Summary")
        print("=" * 60)
        print(f"📊 Tests: {summary['successful_tests']}/{summary['total_tests']} passed ({summary['success_rate']:.1f}%)")
        print(f"⏱️  Duration: {summary['total_duration']:.2f}s (avg: {summary['average_test_duration']:.2f}s)")
        print(f"🏆 Overall Quality: {quality_scores.get('overall_quality', 0.0):.1f}/10")
        print("=" * 60)