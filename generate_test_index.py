"""
Test Dashboard Generator
=======================

Generate a beautiful HTML dashboard showing all test results and analytics.
"""

import json
import time
from pathlib import Path
from typing import Dict, Any, List
from testing_framework.utilities.database_manager import DatabaseManager


class TestIndexGenerator:
    """Generate comprehensive test dashboard with gruvbox styling."""
    
    GRUVBOX_COLORS = {
        'dark0': '#282828',
        'dark1': '#3c3836', 
        'dark2': '#504945',
        'light0': '#ebdbb2',
        'light1': '#d5c4a1',
        'light4': '#928374',
        'red': '#fb4934',
        'green': '#b8bb26',
        'yellow': '#fabd2f',
        'blue': '#83a598',
        'purple': '#d3869b',
        'aqua': '#8ec07c',
        'orange': '#fe8019'
    }
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.db_manager = DatabaseManager()
        
    def generate_dashboard_html(self) -> str:
        """Generate complete dashboard HTML with analytics."""
        
        # Get data from database
        test_history = self.db_manager.get_test_history(limit=20)
        analytics = self.db_manager.get_performance_analytics()
        quality_trends = self.db_manager.get_quality_trends(days=7)
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mido Testing Dashboard - MCPlaywright Style</title>
    <style>
        {self.generate_dashboard_css()}
    </style>
</head>
<body>
    <div class="container">
        {self.generate_header()}
        {self.generate_status_overview(analytics)}
        {self.generate_test_suites_grid()}
        {self.generate_recent_tests_section(test_history)}
        {self.generate_quality_trends_section(quality_trends)}
        {self.generate_analytics_section(analytics)}
        {self.generate_footer()}
    </div>
    
    <script>
        {self.generate_dashboard_javascript()}
    </script>
</body>
</html>"""
    
    def generate_dashboard_css(self) -> str:
        """Generate comprehensive dashboard CSS with gruvbox theme."""
        return f"""
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', 'Consolas', monospace;
            background: {self.GRUVBOX_COLORS['dark0']};
            color: {self.GRUVBOX_COLORS['light0']};
            line-height: 1.4;
            font-size: 14px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 1rem;
        }}
        
        .header {{
            background: linear-gradient(135deg, {self.GRUVBOX_COLORS['dark1']}, {self.GRUVBOX_COLORS['dark2']});
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            padding: 2rem;
            margin-bottom: 1rem;
            text-align: center;
            position: relative;
        }}
        
        .header h1 {{
            color: {self.GRUVBOX_COLORS['blue']};
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }}
        
        .header .subtitle {{
            color: {self.GRUVBOX_COLORS['light1']};
            font-size: 1.1rem;
        }}
        
        .status-overview {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin-bottom: 1rem;
        }}
        
        .status-card {{
            background: {self.GRUVBOX_COLORS['dark1']};
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            padding: 1.5rem;
            text-align: center;
            position: relative;
        }}
        
        .status-card h3 {{
            color: {self.GRUVBOX_COLORS['blue']};
            font-size: 0.9rem;
            text-transform: uppercase;
            margin-bottom: 1rem;
            letter-spacing: 1px;
        }}
        
        .status-value {{
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }}
        
        .status-value.excellent {{ color: {self.GRUVBOX_COLORS['green']}; }}
        .status-value.good {{ color: {self.GRUVBOX_COLORS['aqua']}; }}
        .status-value.warning {{ color: {self.GRUVBOX_COLORS['yellow']}; }}
        .status-value.poor {{ color: {self.GRUVBOX_COLORS['red']}; }}
        
        .status-description {{
            color: {self.GRUVBOX_COLORS['light4']};
            font-size: 0.8rem;
        }}
        
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 1rem;
            margin-bottom: 1rem;
        }}
        
        .card {{
            background: {self.GRUVBOX_COLORS['dark1']};
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            padding: 1.5rem;
        }}
        
        .card h2 {{
            color: {self.GRUVBOX_COLORS['blue']};
            font-size: 1.2rem;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid {self.GRUVBOX_COLORS['dark2']};
        }}
        
        .test-suite-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.75rem;
            margin-bottom: 0.5rem;
            background: {self.GRUVBOX_COLORS['dark0']};
            border-left: 3px solid {self.GRUVBOX_COLORS['purple']};
        }}
        
        .test-suite-item:hover {{
            background: {self.GRUVBOX_COLORS['dark2']};
        }}
        
        .test-suite-name {{
            font-weight: bold;
        }}
        
        .test-suite-status {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}
        
        .status-badge {{
            padding: 0.25rem 0.5rem;
            border-radius: 3px;
            font-size: 0.7rem;
            font-weight: bold;
            text-transform: uppercase;
        }}
        
        .status-badge.passed {{
            background: {self.GRUVBOX_COLORS['green']};
            color: {self.GRUVBOX_COLORS['dark0']};
        }}
        
        .status-badge.failed {{
            background: {self.GRUVBOX_COLORS['red']};
            color: {self.GRUVBOX_COLORS['light0']};
        }}
        
        .status-badge.warning {{
            background: {self.GRUVBOX_COLORS['yellow']};
            color: {self.GRUVBOX_COLORS['dark0']};
        }}
        
        .progress-bar {{
            width: 100%;
            height: 8px;
            background: {self.GRUVBOX_COLORS['dark2']};
            border-radius: 4px;
            overflow: hidden;
            margin: 0.5rem 0;
        }}
        
        .progress-fill {{
            height: 100%;
            transition: width 0.3s ease;
        }}
        
        .progress-fill.excellent {{ background: {self.GRUVBOX_COLORS['green']}; }}
        .progress-fill.good {{ background: {self.GRUVBOX_COLORS['aqua']}; }}
        .progress-fill.warning {{ background: {self.GRUVBOX_COLORS['yellow']}; }}
        .progress-fill.poor {{ background: {self.GRUVBOX_COLORS['red']}; }}
        
        .history-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.5rem;
            margin-bottom: 0.25rem;
            border-bottom: 1px solid {self.GRUVBOX_COLORS['dark2']};
            font-size: 0.85rem;
        }}
        
        .history-time {{
            color: {self.GRUVBOX_COLORS['light4']};
            font-size: 0.75rem;
        }}
        
        .chart-container {{
            height: 200px;
            background: {self.GRUVBOX_COLORS['dark0']};
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            padding: 1rem;
            margin: 1rem 0;
            position: relative;
        }}
        
        .chart-placeholder {{
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100%;
            color: {self.GRUVBOX_COLORS['light4']};
            font-style: italic;
        }}
        
        .footer {{
            text-align: center;
            padding: 2rem;
            color: {self.GRUVBOX_COLORS['light4']};
            font-size: 0.8rem;
            border-top: 1px solid {self.GRUVBOX_COLORS['dark2']};
            margin-top: 2rem;
        }}
        
        .link {{
            color: {self.GRUVBOX_COLORS['blue']};
            text-decoration: none;
        }}
        
        .link:hover {{
            color: {self.GRUVBOX_COLORS['aqua']};
            text-decoration: underline;
        }}
        
        .metric-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin: 1rem 0;
        }}
        
        .metric-item {{
            background: {self.GRUVBOX_COLORS['dark0']};
            padding: 1rem;
            border-left: 3px solid {self.GRUVBOX_COLORS['orange']};
        }}
        
        .metric-title {{
            color: {self.GRUVBOX_COLORS['orange']};
            font-size: 0.8rem;
            text-transform: uppercase;
            margin-bottom: 0.5rem;
        }}
        
        .metric-value {{
            font-size: 1.5rem;
            font-weight: bold;
            color: {self.GRUVBOX_COLORS['light0']};
        }}
        """
    
    def generate_header(self) -> str:
        """Generate dashboard header."""
        return f"""
        <div class="header">
            <h1>🎯 Mido Testing Dashboard</h1>
            <div class="subtitle">MCPlaywright-Style Comprehensive Testing Framework</div>
            <div class="subtitle">Generated on {time.strftime('%Y-%m-%d %H:%M:%S')}</div>
        </div>
        """
    
    def generate_status_overview(self, analytics: Dict[str, Any]) -> str:
        """Generate status overview cards."""
        overall_stats = analytics.get('overall_statistics', {})
        
        total_tests = overall_stats.get('total_tests', 0)
        success_rate = overall_stats.get('success_rate', 0)
        avg_quality = overall_stats.get('average_quality', 0)
        avg_duration = overall_stats.get('average_duration', 0)
        
        # Determine status classes
        success_class = 'excellent' if success_rate >= 90 else 'good' if success_rate >= 75 else 'warning' if success_rate >= 50 else 'poor'
        quality_class = 'excellent' if avg_quality >= 8.5 else 'good' if avg_quality >= 7 else 'warning' if avg_quality >= 5 else 'poor'
        
        return f"""
        <div class="status-overview">
            <div class="status-card">
                <h3>Total Tests</h3>
                <div class="status-value">{total_tests}</div>
                <div class="status-description">Executed tests</div>
            </div>
            
            <div class="status-card">
                <h3>Success Rate</h3>
                <div class="status-value {success_class}">{success_rate:.1f}%</div>
                <div class="status-description">Passing tests</div>
            </div>
            
            <div class="status-card">
                <h3>Quality Score</h3>
                <div class="status-value {quality_class}">{avg_quality:.1f}/10</div>
                <div class="status-description">Average quality</div>
            </div>
            
            <div class="status-card">
                <h3>Performance</h3>
                <div class="status-value">{avg_duration:.2f}s</div>
                <div class="status-description">Average duration</div>
            </div>
        </div>
        """
    
    def generate_test_suites_grid(self) -> str:
        """Generate test suites overview grid."""
        
        # Get recent test files in reports directory
        report_files = list(self.output_dir.glob("*.html"))
        test_suites = []
        
        suite_info = [
            ("CLI Scripts Testing", "test_cli_scripts", "Comprehensive CLI script testing with mocking"),
            ("Performance Benchmarks", "test_performance_benchmarks", "Performance testing and regression detection"),
            ("Backend Integration", "test_backend_integration", "MIDI backend integration testing"),
            ("Property-Based Tests", "test_property_based", "Hypothesis-based property testing"),
        ]
        
        suites_html = ""
        for suite_name, suite_id, description in suite_info:
            # Find corresponding report file
            matching_files = [f for f in report_files if suite_id in f.name]
            
            if matching_files:
                latest_file = max(matching_files, key=lambda f: f.stat().st_mtime)
                status = "passed"
                report_link = f'<a href="{latest_file.name}" class="link">View Report</a>'
            else:
                status = "warning"
                report_link = '<span style="color: #928374;">No recent report</span>'
            
            suites_html += f"""
            <div class="test-suite-item">
                <div>
                    <div class="test-suite-name">{suite_name}</div>
                    <div style="font-size: 0.8rem; color: #928374; margin-top: 0.25rem;">{description}</div>
                </div>
                <div class="test-suite-status">
                    <span class="status-badge {status}">{status}</span>
                    {report_link}
                </div>
            </div>
            """
        
        return f"""
        <div class="grid">
            <div class="card">
                <h2>🧪 Test Suites</h2>
                {suites_html}
            </div>
        </div>
        """
    
    def generate_recent_tests_section(self, test_history: List[Dict[str, Any]]) -> str:
        """Generate recent tests section."""
        if not test_history:
            history_html = '<div class="history-item">No test history available</div>'
        else:
            history_html = ""
            for test in test_history[:10]:  # Show last 10 tests
                timestamp = time.strftime('%m/%d %H:%M', time.localtime(test['timestamp']))
                status = "passed" if test['success'] else "failed"
                quality_score = test.get('quality_score', 0)
                
                history_html += f"""
                <div class="history-item">
                    <div>
                        <strong>{test['test_name']}</strong>
                        <span style="margin-left: 0.5rem;">Quality: {quality_score:.1f}</span>
                    </div>
                    <div>
                        <span class="status-badge {status}">{status}</span>
                        <span class="history-time">{timestamp}</span>
                    </div>
                </div>
                """
        
        return f"""
        <div class="grid">
            <div class="card">
                <h2>📋 Recent Tests</h2>
                {history_html}
            </div>
        </div>
        """
    
    def generate_quality_trends_section(self, quality_trends: Dict[str, Any]) -> str:
        """Generate quality trends visualization."""
        avg_quality = quality_trends.get('average_quality', 0)
        success_rate = quality_trends.get('success_rate', 0)
        total_tests = quality_trends.get('total_tests', 0)
        
        return f"""
        <div class="grid">
            <div class="card">
                <h2>📈 Quality Trends (7 days)</h2>
                <div class="metric-grid">
                    <div class="metric-item">
                        <div class="metric-title">Average Quality</div>
                        <div class="metric-value">{avg_quality:.1f}/10</div>
                    </div>
                    <div class="metric-item">
                        <div class="metric-title">Success Rate</div>
                        <div class="metric-value">{success_rate:.1f}%</div>
                    </div>
                    <div class="metric-item">
                        <div class="metric-title">Tests Run</div>
                        <div class="metric-value">{total_tests}</div>
                    </div>
                </div>
                <div class="chart-container">
                    <div class="chart-placeholder">
                        📊 Quality trend chart would be rendered here<br>
                        (Integration with Chart.js for future enhancement)
                    </div>
                </div>
            </div>
        </div>
        """
    
    def generate_analytics_section(self, analytics: Dict[str, Any]) -> str:
        """Generate analytics section."""
        test_type_breakdown = analytics.get('test_type_breakdown', [])
        
        breakdown_html = ""
        for test_type_data in test_type_breakdown:
            test_type = test_type_data.get('test_type', 'unknown')
            count = test_type_data.get('count', 0)
            avg_quality = test_type_data.get('avg_quality', 0)
            
            quality_class = 'excellent' if avg_quality >= 8.5 else 'good' if avg_quality >= 7 else 'warning'
            
            breakdown_html += f"""
            <div class="metric-item">
                <div class="metric-title">{test_type.title()}</div>
                <div class="metric-value">{count} tests</div>
                <div class="progress-bar">
                    <div class="progress-fill {quality_class}" style="width: {(avg_quality/10)*100:.1f}%"></div>
                </div>
                <div style="font-size: 0.8rem; color: #928374;">Quality: {avg_quality:.1f}/10</div>
            </div>
            """
        
        return f"""
        <div class="card">
            <h2>📊 Test Analytics</h2>
            <div class="metric-grid">
                {breakdown_html}
            </div>
        </div>
        """
    
    def generate_footer(self) -> str:
        """Generate dashboard footer."""
        return f"""
        <div class="footer">
            Generated by MCPlaywright Testing Framework v1.0<br>
            <a href="https://github.com/mido/mido" class="link">Mido Project</a> • 
            <a href="run_all_tests.py" class="link">Run Tests</a> • 
            <a href="reports/" class="link">All Reports</a>
        </div>
        """
    
    def generate_dashboard_javascript(self) -> str:
        """Generate JavaScript for interactive features."""
        return """
        // Auto-refresh every 5 minutes
        setTimeout(() => {
            window.location.reload();
        }, 300000);
        
        // Add tooltips and interactive features
        document.addEventListener('DOMContentLoaded', function() {
            // Add hover effects
            const cards = document.querySelectorAll('.card, .status-card');
            cards.forEach(card => {
                card.addEventListener('mouseenter', function() {
                    this.style.transform = 'translateY(-2px)';
                    this.style.boxShadow = '0 4px 8px rgba(0,0,0,0.3)';
                });
                
                card.addEventListener('mouseleave', function() {
                    this.style.transform = 'translateY(0)';
                    this.style.boxShadow = 'none';
                });
            });
        });
        """
    
    def generate_and_save_index(self, filename: str = "index.html") -> str:
        """Generate and save the dashboard index file."""
        html_content = self.generate_dashboard_html()
        output_path = self.output_dir / filename
        
        output_path.write_text(html_content, encoding='utf-8')
        
        print(f"📊 Test Dashboard generated: {output_path.absolute()}")
        return str(output_path.absolute())


if __name__ == "__main__":
    generator = TestIndexGenerator()
    generator.generate_and_save_index()