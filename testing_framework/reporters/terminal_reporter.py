"""
Terminal Reporter for MCPlaywright-style Testing
===============================================

Real-time terminal output with gruvbox styling for live test monitoring.
"""

from typing import Any, Dict, Optional
import time

from .base_reporter import BaseReporter


class TerminalReporter(BaseReporter):
    """Real-time terminal reporter with gruvbox-styled output."""
    
    # ANSI color codes for gruvbox theme
    COLORS = {
        'dark0': '\033[48;2;40;40;40m',     # Background
        'light0': '\033[38;2;235;219;178m', # Main text
        'red': '\033[38;2;251;73;52m',      # Error
        'green': '\033[38;2;184;187;38m',   # Success
        'yellow': '\033[38;2;250;189;47m',  # Warning
        'blue': '\033[38;2;131;165;152m',   # Info
        'purple': '\033[38;2;211;134;155m', # Accent
        'aqua': '\033[38;2;142;192;124m',   # Good
        'orange': '\033[38;2;254;128;25m',  # Command
        'reset': '\033[0m'
    }
    
    def __init__(self, test_name: str, verbose: bool = True):
        super().__init__(test_name)
        self.verbose = verbose
        self.print_header()
    
    def print_header(self):
        """Print terminal header with gruvbox styling."""
        print(f"\n{self.COLORS['blue']}{'=' * 60}{self.COLORS['reset']}")
        print(f"{self.COLORS['light0']}🎯 MCPlaywright Test: {self.COLORS['aqua']}{self.test_name}{self.COLORS['reset']}")
        print(f"{self.COLORS['blue']}{'=' * 60}{self.COLORS['reset']}")
        print(f"{self.COLORS['yellow']}Started at: {time.strftime('%Y-%m-%d %H:%M:%S')}{self.COLORS['reset']}\n")
    
    def log_processing_step(self, step: str, details: Optional[Dict[str, Any]] = None):
        """Log processing step with real-time output."""
        super().log_processing_step(step, details)
        
        if self.verbose:
            timestamp = time.strftime('%H:%M:%S')
            print(f"{self.COLORS['purple']}[{timestamp}]{self.COLORS['reset']} {step}")
            
            if details and self.verbose:
                for key, value in details.items():
                    print(f"  {self.COLORS['light0']}{key}: {value}{self.COLORS['reset']}")
    
    def log_assertion(self, description: str, passed: bool, expected: Any = None, 
                     actual: Any = None, details: Optional[Dict] = None):
        """Log assertion with colored output."""
        super().log_assertion(description, passed, expected, actual, details)
        
        status_color = self.COLORS['green'] if passed else self.COLORS['red']
        status_symbol = "✅" if passed else "❌"
        
        print(f"{status_color}{status_symbol} {description}{self.COLORS['reset']}")
        
        if not passed and expected is not None:
            print(f"  {self.COLORS['yellow']}Expected: {expected}{self.COLORS['reset']}")
            print(f"  {self.COLORS['orange']}Actual: {actual}{self.COLORS['reset']}")
    
    def log_error(self, error: Exception, context: Optional[str] = None):
        """Log error with highlighting."""
        super().log_error(error, context)
        
        print(f"{self.COLORS['red']}🚨 ERROR: {error}{self.COLORS['reset']}")
        if context:
            print(f"  {self.COLORS['yellow']}Context: {context}{self.COLORS['reset']}")
    
    def add_quality_metric(self, metric_name: str, score: float, description: str):
        """Log quality metric."""
        super().add_quality_metric(metric_name, score, description)
        
        if score >= 8.5:
            color = self.COLORS['green']
            label = "EXCELLENT"
        elif score >= 7.0:
            color = self.COLORS['aqua']
            label = "GOOD"
        elif score >= 5.0:
            color = self.COLORS['yellow']
            label = "FAIR"
        else:
            color = self.COLORS['red']
            label = "POOR"
        
        print(f"{self.COLORS['blue']}📊 {metric_name}: {color}{score:.1f}/10 ({label}){self.COLORS['reset']}")
    
    def print_summary(self):
        """Print test summary."""
        stats = self.get_summary_stats()
        duration = stats['duration']
        
        print(f"\n{self.COLORS['blue']}{'=' * 60}{self.COLORS['reset']}")
        print(f"{self.COLORS['light0']}📋 Test Summary{self.COLORS['reset']}")
        print(f"{self.COLORS['blue']}{'=' * 60}{self.COLORS['reset']}")
        
        # Success rate
        success_color = self.COLORS['green'] if stats['success_rate'] == 100 else self.COLORS['yellow']
        print(f"{self.COLORS['light0']}Assertions: {success_color}{stats['passed_assertions']}/{stats['total_assertions']} passed ({stats['success_rate']:.1f}%){self.COLORS['reset']}")
        
        # Duration
        print(f"{self.COLORS['light0']}Duration: {self.COLORS['aqua']}{duration:.2f}s{self.COLORS['reset']}")
        
        # Errors
        if stats['total_errors'] > 0:
            print(f"{self.COLORS['red']}Errors: {stats['total_errors']}{self.COLORS['reset']}")
        else:
            print(f"{self.COLORS['green']}No errors{self.COLORS['reset']}")
        
        # Quality metrics
        if self.data['quality_metrics']:
            print(f"\n{self.COLORS['blue']}Quality Metrics:{self.COLORS['reset']}")
            for metric_name, metric_data in self.data['quality_metrics'].items():
                score = metric_data['score']
                color = self.COLORS['green'] if score >= 8 else self.COLORS['yellow'] if score >= 6 else self.COLORS['red']
                print(f"  {metric_name}: {color}{score:.1f}/10{self.COLORS['reset']}")
        
        print(f"{self.COLORS['blue']}{'=' * 60}{self.COLORS['reset']}\n")
    
    async def finalize(self, output_path: Optional[str] = None) -> Dict[str, Any]:
        """Finalize terminal output and return summary."""
        self.print_summary()
        
        stats = self.get_summary_stats()
        
        # Calculate overall quality score
        quality_scores = [m['score'] for m in self.data['quality_metrics'].values()]
        overall_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
        
        return {
            'reporter_type': 'terminal',
            'test_name': self.test_name,
            'success': stats['success_rate'] == 100,
            'quality_score': overall_quality,
            'stats': stats,
            'timestamp': self.timestamp,
            'output_summary': f"Terminal output for {self.test_name}"
        }