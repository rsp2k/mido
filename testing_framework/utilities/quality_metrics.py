"""
Comprehensive Quality Assessment Engine
======================================

Calculate quality scores for test results with detailed metrics.
"""

from typing import Dict, Any, List
import time


class QualityMetrics:
    """Comprehensive quality assessment for test results."""
    
    def calculate_quality_scores(self, test_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate comprehensive quality metrics (0-10 scale)."""
        return {
            'functional_quality': self._assess_functional_quality(test_data),
            'performance_quality': self._assess_performance_quality(test_data),
            'code_coverage_quality': self._assess_coverage_quality(test_data),
            'error_handling_quality': self._assess_error_handling_quality(test_data),
            'documentation_quality': self._assess_documentation_quality(test_data),
            'overall_quality': self._calculate_overall_score(test_data)
        }
    
    def _assess_functional_quality(self, test_data: Dict[str, Any]) -> float:
        """Assess functional test quality (0-10)."""
        assertions = test_data.get('assertions', [])
        if not assertions:
            return 0.0
        
        passed = sum(1 for a in assertions if a['passed'])
        base_score = (passed / len(assertions)) * 10
        
        # Bonus for comprehensive testing
        if len(assertions) >= 10:
            base_score = min(10.0, base_score + 0.5)
        
        # Penalty for errors
        errors = len(test_data.get('errors', []))
        if errors > 0:
            base_score = max(0.0, base_score - (errors * 0.5))
        
        return base_score
    
    def _assess_performance_quality(self, test_data: Dict[str, Any]) -> float:
        """Assess performance quality based on test execution times."""
        suite_summary = test_data.get('suite_summary', {})
        avg_duration = suite_summary.get('average_test_duration', 0)
        
        # Performance scoring based on average test duration
        if avg_duration == 0:
            return 5.0  # Neutral score for instant tests
        elif avg_duration < 0.1:
            return 10.0  # Excellent - very fast tests
        elif avg_duration < 0.5:
            return 8.5   # Good - fast tests
        elif avg_duration < 2.0:
            return 7.0   # Acceptable - moderate speed
        elif avg_duration < 5.0:
            return 5.0   # Slow but tolerable
        else:
            return 2.0   # Poor - very slow tests
    
    def _assess_coverage_quality(self, test_data: Dict[str, Any]) -> float:
        """Assess code coverage quality."""
        # This would integrate with coverage.py in a real implementation
        # For now, estimate based on test comprehensiveness
        test_results = test_data.get('test_results', [])
        processing_steps = test_data.get('processing_steps', [])
        
        if not test_results:
            return 0.0
        
        # Estimate coverage based on test diversity and thoroughness
        base_score = min(8.0, len(test_results) * 1.5)  # More tests = better coverage
        
        # Bonus for detailed processing steps (indicates thorough testing)
        if len(processing_steps) > len(test_results) * 3:
            base_score = min(10.0, base_score + 1.0)
        
        return base_score
    
    def _assess_error_handling_quality(self, test_data: Dict[str, Any]) -> float:
        """Assess error handling and robustness."""
        errors = test_data.get('errors', [])
        test_results = test_data.get('test_results', [])
        
        if not test_results:
            return 5.0  # Neutral for no tests
        
        error_rate = len(errors) / len(test_results)
        
        if error_rate == 0:
            return 10.0  # Perfect - no errors
        elif error_rate < 0.1:
            return 8.0   # Good - very few errors
        elif error_rate < 0.25:
            return 6.0   # Acceptable - some errors
        elif error_rate < 0.5:
            return 4.0   # Poor - many errors
        else:
            return 2.0   # Very poor - mostly errors
    
    def _assess_documentation_quality(self, test_data: Dict[str, Any]) -> float:
        """Assess documentation and reporting quality."""
        processing_steps = test_data.get('processing_steps', [])
        assertions = test_data.get('assertions', [])
        
        score = 5.0  # Base score
        
        # Points for detailed processing steps
        if len(processing_steps) > 5:
            score += 1.0
        
        # Points for descriptive assertions
        descriptive_assertions = sum(1 for a in assertions 
                                   if a.get('description') and len(a['description']) > 10)
        if descriptive_assertions > len(assertions) * 0.8:
            score += 1.5
        
        # Points for structured test data
        if test_data.get('inputs') and test_data.get('outputs'):
            score += 1.0
        
        return min(10.0, score)
    
    def _calculate_overall_score(self, test_data: Dict[str, Any]) -> float:
        """Calculate weighted overall quality score."""
        scores = []
        
        # Functional quality (40% weight)
        functional_score = self._assess_functional_quality(test_data)
        scores.append(functional_score * 0.4)
        
        # Performance quality (25% weight)
        performance_score = self._assess_performance_quality(test_data)
        scores.append(performance_score * 0.25)
        
        # Error handling quality (20% weight)
        error_handling_score = self._assess_error_handling_quality(test_data)
        scores.append(error_handling_score * 0.2)
        
        # Documentation quality (15% weight)
        documentation_score = self._assess_documentation_quality(test_data)
        scores.append(documentation_score * 0.15)
        
        return sum(scores)
    
    def generate_quality_report(self, test_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive quality assessment report."""
        scores = self.calculate_quality_scores(test_data)
        
        return {
            'overall_assessment': self._get_quality_label(scores['overall_quality']),
            'scores': scores,
            'recommendations': self._generate_recommendations(scores, test_data),
            'benchmark_comparison': self._compare_to_benchmarks(scores),
            'improvement_areas': self._identify_improvement_areas(scores)
        }
    
    def _get_quality_label(self, score: float) -> str:
        """Get quality label for score."""
        if score >= 9.0:
            return "Excellent"
        elif score >= 8.0:
            return "Very Good"
        elif score >= 7.0:
            return "Good"
        elif score >= 6.0:
            return "Fair"
        elif score >= 5.0:
            return "Poor"
        else:
            return "Very Poor"
    
    def _generate_recommendations(self, scores: Dict[str, float], test_data: Dict[str, Any]) -> List[str]:
        """Generate improvement recommendations."""
        recommendations = []
        
        if scores['functional_quality'] < 7.0:
            recommendations.append("Increase test assertion coverage and reduce failures")
        
        if scores['performance_quality'] < 7.0:
            recommendations.append("Optimize test execution speed and reduce timeouts")
        
        if scores['code_coverage_quality'] < 7.0:
            recommendations.append("Add more comprehensive test cases to improve coverage")
        
        if scores['error_handling_quality'] < 7.0:
            recommendations.append("Improve error handling and add negative test cases")
        
        if scores['documentation_quality'] < 7.0:
            recommendations.append("Add more descriptive test documentation and comments")
        
        return recommendations
    
    def _compare_to_benchmarks(self, scores: Dict[str, float]) -> Dict[str, str]:
        """Compare scores to industry benchmarks."""
        benchmarks = {
            'functional_quality': 8.5,
            'performance_quality': 7.0,
            'code_coverage_quality': 8.0,
            'error_handling_quality': 8.0,
            'documentation_quality': 7.5,
            'overall_quality': 8.0
        }
        
        comparison = {}
        for metric, score in scores.items():
            benchmark = benchmarks.get(metric, 7.0)
            if score >= benchmark:
                comparison[metric] = "Above benchmark"
            elif score >= benchmark - 1.0:
                comparison[metric] = "Near benchmark"
            else:
                comparison[metric] = "Below benchmark"
        
        return comparison
    
    def _identify_improvement_areas(self, scores: Dict[str, float]) -> List[str]:
        """Identify areas needing the most improvement."""
        sorted_scores = sorted(scores.items(), key=lambda x: x[1])
        
        improvement_areas = []
        for metric, score in sorted_scores[:3]:  # Top 3 lowest scores
            if score < 7.0:
                improvement_areas.append(metric.replace('_', ' ').title())
        
        return improvement_areas