"""
Unified Test Runner for Mido Testing Improvements
================================================

Execute all test suites with comprehensive reporting and analytics.
"""

import asyncio
import sys
import time
from pathlib import Path
from typing import Dict, Any, List

# Import all test suites
from tests.test_cli_scripts import run_cli_scripts_test
from tests.test_performance_benchmarks import run_performance_benchmarks
from tests.test_backend_integration import run_backend_integration_tests
from tests.test_property_based import run_property_based_tests

# Import framework components
from testing_framework.reporters.browser_reporter import BrowserTestReporter
from testing_framework.utilities.database_manager import DatabaseManager
from testing_framework.utilities.quality_metrics import QualityMetrics


class MasterTestRunner:
    """Master test runner coordinating all testing suites."""
    
    def __init__(self):
        self.reporter = BrowserTestReporter("mido_comprehensive_test_suite")
        self.db_manager = DatabaseManager()
        self.quality_metrics = QualityMetrics()
        self.suite_results = {}
        self.overall_start_time = time.time()
        
    async def run_all_test_suites(self) -> Dict[str, Any]:
        """Execute all test suites in coordinated manner."""
        
        self.reporter.log_test_start(
            "Mido Comprehensive Test Suite",
            "Complete testing framework with CLI, performance, backend, and property-based tests"
        )
        
        # Define test suites to run
        test_suites = [
            ("CLI Scripts Testing", run_cli_scripts_test),
            ("Performance Benchmarks", run_performance_benchmarks),
            ("Backend Integration", run_backend_integration_tests),
            ("Property-Based Tests", run_property_based_tests)
        ]
        
        print("🚀 Starting Mido Comprehensive Test Suite")
        print("=" * 60)
        
        # Run each test suite
        for suite_name, test_function in test_suites:
            print(f"\n📋 Running {suite_name}...")
            suite_start_time = time.time()
            
            try:
                result = await test_function()
                suite_duration = time.time() - suite_start_time
                
                # Store results
                self.suite_results[suite_name] = {
                    **result,
                    'duration': suite_duration,
                    'started_at': suite_start_time
                }
                
                # Log suite completion
                status = "✅ PASSED" if result['success'] else "❌ FAILED"
                print(f"{status} {suite_name} ({suite_duration:.2f}s)")
                
                if result.get('quality_score'):
                    print(f"   Quality Score: {result['quality_score']:.1f}/10")
                
                if result.get('report_path'):
                    print(f"   Report: {result['report_path']}")
                
                self.reporter.log_processing_step(
                    f"{status} {suite_name}",
                    {
                        'duration': suite_duration,
                        'success': result['success'],
                        'quality_score': result.get('quality_score', 0),
                        'report_path': result.get('report_path', '')
                    }
                )
                
            except Exception as e:
                suite_duration = time.time() - suite_start_time
                print(f"❌ FAILED {suite_name} ({suite_duration:.2f}s) - Error: {e}")
                
                self.suite_results[suite_name] = {
                    'success': False,
                    'error': str(e),
                    'duration': suite_duration,
                    'started_at': suite_start_time
                }
                
                self.reporter.log_error(e, f"Test suite: {suite_name}")
        
        # Calculate overall results
        total_duration = time.time() - self.overall_start_time
        successful_suites = sum(1 for r in self.suite_results.values() if r.get('success', False))
        total_suites = len(self.suite_results)
        overall_success_rate = (successful_suites / total_suites) * 100
        
        # Calculate overall quality score
        quality_scores = [r.get('quality_score', 0) for r in self.suite_results.values() if r.get('quality_score')]
        overall_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        # Print summary
        print("\n" + "=" * 60)
        print("📊 Test Suite Summary")
        print("=" * 60)
        print(f"Total Suites: {successful_suites}/{total_suites} passed ({overall_success_rate:.1f}%)")
        print(f"Total Duration: {total_duration:.2f}s")
        print(f"Overall Quality: {overall_quality:.1f}/10")
        
        # Add summary to reporter
        summary_data = {
            'total_suites': total_suites,
            'successful_suites': successful_suites,
            'success_rate': overall_success_rate,
            'total_duration': total_duration,
            'overall_quality': overall_quality,
            'suite_details': self.suite_results
        }
        
        self.reporter.add_output('test_suite_summary', summary_data, "Complete test suite execution summary")
        
        # Add quality metrics
        quality_assessment = self.quality_metrics.generate_quality_report({
            'test_results': [{'success': r.get('success', False)} for r in self.suite_results.values()],
            'suite_summary': summary_data,
            'assertions': [{'passed': r.get('success', False)} for r in self.suite_results.values()]
        })
        
        for metric_name, score in quality_assessment['scores'].items():
            self.reporter.add_quality_metric(metric_name, score, f"Assessment of {metric_name}")
        
        # Generate final master report
        self.reporter.log_test_end(
            overall_success_rate == 100,
            f"Comprehensive test suite completed with {successful_suites}/{total_suites} suites passing"
        )
        
        final_report = await self.reporter.finalize()
        
        # Register with database
        report_id = self.db_manager.register_test_report({
            'test_name': 'comprehensive_test_suite',
            'test_type': 'suite',
            'timestamp': time.time(),
            'duration': total_duration,
            'success': overall_success_rate == 100,
            'quality_score': overall_quality,
            'file_path': final_report['file_path'],
            'metadata': summary_data
        })
        
        print(f"\n📄 Master Report: {final_report['file_path']}")
        print(f"📊 Database ID: {report_id}")
        
        return {
            'success': overall_success_rate == 100,
            'master_report_path': final_report['file_path'],
            'overall_quality': overall_quality,
            'suite_results': self.suite_results,
            'summary': summary_data,
            'database_id': report_id
        }


async def generate_coverage_report():
    """Generate test coverage report if pytest-cov is available."""
    try:
        import subprocess
        
        print("\n📈 Generating coverage report...")
        
        # Run coverage on the mido package
        result = subprocess.run([
            sys.executable, '-m', 'pytest', 
            '--cov=mido',
            '--cov-report=html:reports/coverage',
            '--cov-report=term',
            'tests/',
            '-v'
        ], capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✅ Coverage report generated successfully")
            print(f"📊 HTML Coverage Report: reports/coverage/index.html")
            return True
        else:
            print(f"⚠️ Coverage generation had issues: {result.stderr}")
            return False
            
    except ImportError:
        print("⚠️ pytest-cov not available, skipping coverage report")
        return False
    except subprocess.TimeoutExpired:
        print("⚠️ Coverage generation timed out")
        return False
    except Exception as e:
        print(f"⚠️ Coverage generation error: {e}")
        return False


async def main():
    """Main execution function."""
    print("🎯 Mido Testing Framework - MCPlaywright Style")
    print("=" * 60)
    
    # Create reports directory
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)
    
    # Run comprehensive test suite
    runner = MasterTestRunner()
    results = await runner.run_all_test_suites()
    
    # Generate coverage report
    coverage_success = await generate_coverage_report()
    
    # Final summary
    print("\n" + "🏁 FINAL RESULTS" + " " * 44)
    print("=" * 60)
    print(f"Overall Success: {'✅ PASS' if results['success'] else '❌ FAIL'}")
    print(f"Quality Score: {results['overall_quality']:.1f}/10")
    print(f"Coverage Report: {'✅ Generated' if coverage_success else '❌ Not generated'}")
    print(f"Master Report: {results['master_report_path']}")
    
    # Exit with appropriate code
    sys.exit(0 if results['success'] else 1)


if __name__ == "__main__":
    asyncio.run(main())