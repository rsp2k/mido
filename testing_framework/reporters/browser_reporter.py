"""
MCPlaywright-style Browser Reporter with Gruvbox Theme
======================================================

Beautiful HTML test reports with terminal aesthetic and comprehensive analytics.
"""

from typing import Any, Dict, Optional
from pathlib import Path
import time
import json
import uuid

from .base_reporter import BaseReporter


class BrowserTestReporter(BaseReporter):
    """Generate beautiful HTML reports with gruvbox terminal aesthetic."""
    
    # Gruvbox color palette
    GRUVBOX_COLORS = {
        'dark0': '#282828',      # Main background
        'dark1': '#3c3836',      # Secondary background  
        'dark2': '#504945',      # Border color
        'light0': '#ebdbb2',     # Main text
        'light1': '#d5c4a1',     # Secondary text
        'light4': '#928374',     # Muted text
        'red': '#fb4934',        # Error states
        'green': '#b8bb26',      # Success states
        'yellow': '#fabd2f',     # Warning/stats
        'blue': '#83a598',       # Headers/links
        'purple': '#d3869b',     # Accents
        'aqua': '#8ec07c',       # Info states
        'orange': '#fe8019'      # Commands/prompts
    }
    
    def __init__(self, test_name: str, output_dir: str = "reports"):
        super().__init__(test_name)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.report_id = f"test_{int(time.time())}_{uuid.uuid4().hex[:8]}"
    
    def generate_gruvbox_html_report(self) -> str:
        """Generate complete HTML report with gruvbox terminal aesthetic."""
        stats = self.get_summary_stats()
        
        # Generate status line (vim-style)
        status_line = self.generate_status_line(stats)
        
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MCPlaywright Test Report - {self.test_name}</title>
    <style>
        {self.generate_gruvbox_css()}
    </style>
</head>
<body>
    <div class="container">
        {self.generate_header_section(stats)}
        {self.generate_status_line_section(status_line)}
        {self.generate_command_section()}
        {self.generate_metrics_section()}
        {self.generate_assertions_section()}
        {self.generate_processing_steps_section()}
        {self.generate_errors_section()}
        {self.generate_footer_section()}
    </div>
    
    <script>
        {self.generate_javascript()}
    </script>
</body>
</html>"""
    
    def generate_gruvbox_css(self) -> str:
        """Generate comprehensive gruvbox-themed CSS."""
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
            max-width: 1200px;
            margin: 0 auto;
            padding: 0.5rem;
        }}
        
        .header {{
            background: {self.GRUVBOX_COLORS['dark1']};
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            padding: 1.5rem;
            margin-bottom: 0.5rem;
            position: relative;
        }}
        
        .header h1 {{
            color: {self.GRUVBOX_COLORS['blue']};
            font-size: 2rem;
            font-weight: bold;
            margin: 0 0 0.25rem 0;
        }}
        
        .header .subtitle {{
            color: {self.GRUVBOX_COLORS['light1']};
            font-size: 0.9rem;
            margin-bottom: 1rem;
        }}
        
        .status-line {{
            background: {self.GRUVBOX_COLORS['blue']};
            color: {self.GRUVBOX_COLORS['light0']};
            padding: 0.25rem 1rem;
            font-size: 0.75rem;
            margin-bottom: 0.5rem;
            border-left: 2px solid {self.GRUVBOX_COLORS['aqua']};
            font-weight: bold;
        }}
        
        .command-line {{
            background: {self.GRUVBOX_COLORS['dark0']};
            color: {self.GRUVBOX_COLORS['light0']};
            padding: 0.5rem 1rem;
            font-size: 0.8rem;
            margin-bottom: 0.5rem;
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            border-left: 3px solid {self.GRUVBOX_COLORS['orange']};
        }}
        
        .command-line::before {{
            content: '❯ ';
            color: {self.GRUVBOX_COLORS['orange']};
            font-weight: bold;
        }}
        
        .section {{
            background: {self.GRUVBOX_COLORS['dark1']};
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            margin-bottom: 0.5rem;
            overflow: hidden;
        }}
        
        .section-header {{
            background: {self.GRUVBOX_COLORS['dark2']};
            color: {self.GRUVBOX_COLORS['light0']};
            padding: 0.5rem 1rem;
            font-weight: bold;
            cursor: pointer;
            user-select: none;
            border-bottom: 1px solid {self.GRUVBOX_COLORS['dark2']};
        }}
        
        .section-header:hover {{
            background: {self.GRUVBOX_COLORS['dark0']};
        }}
        
        .section-content {{
            padding: 1rem;
        }}
        
        .metric-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin-bottom: 1rem;
        }}
        
        .metric-card {{
            background: {self.GRUVBOX_COLORS['dark0']};
            border: 1px solid {self.GRUVBOX_COLORS['dark2']};
            padding: 1rem;
            border-radius: 4px;
        }}
        
        .metric-title {{
            color: {self.GRUVBOX_COLORS['blue']};
            font-size: 0.8rem;
            text-transform: uppercase;
            margin-bottom: 0.5rem;
        }}
        
        .metric-score {{
            font-size: 1.5rem;
            font-weight: bold;
            margin-bottom: 0.25rem;
        }}
        
        .metric-score.excellent {{ color: {self.GRUVBOX_COLORS['green']}; }}
        .metric-score.good {{ color: {self.GRUVBOX_COLORS['aqua']}; }}
        .metric-score.warning {{ color: {self.GRUVBOX_COLORS['yellow']}; }}
        .metric-score.poor {{ color: {self.GRUVBOX_COLORS['red']}; }}
        
        .progress-bar {{
            width: 100%;
            height: 8px;
            background: {self.GRUVBOX_COLORS['dark2']};
            border-radius: 4px;
            overflow: hidden;
            margin-top: 0.5rem;
        }}
        
        .progress-fill {{
            height: 100%;
            transition: width 0.3s ease;
        }}
        
        .progress-fill.excellent {{ background: {self.GRUVBOX_COLORS['green']}; }}
        .progress-fill.good {{ background: {self.GRUVBOX_COLORS['aqua']}; }}
        .progress-fill.warning {{ background: {self.GRUVBOX_COLORS['yellow']}; }}
        .progress-fill.poor {{ background: {self.GRUVBOX_COLORS['red']}; }}
        
        .assertion {{
            padding: 0.5rem;
            margin-bottom: 0.5rem;
            border-left: 3px solid;
            font-size: 0.85rem;
        }}
        
        .assertion.passed {{
            border-left-color: {self.GRUVBOX_COLORS['green']};
            background: rgba(184, 187, 38, 0.1);
        }}
        
        .assertion.failed {{
            border-left-color: {self.GRUVBOX_COLORS['red']};
            background: rgba(251, 73, 52, 0.1);
        }}
        
        .assertion-header {{
            font-weight: bold;
            margin-bottom: 0.25rem;
        }}
        
        .assertion.passed .assertion-header::before {{
            content: '✅ ';
        }}
        
        .assertion.failed .assertion-header::before {{
            content: '❌ ';
        }}
        
        .processing-step {{
            padding: 0.5rem;
            margin-bottom: 0.25rem;
            font-size: 0.85rem;
            border-left: 2px solid {self.GRUVBOX_COLORS['purple']};
            background: rgba(211, 134, 155, 0.05);
        }}
        
        .processing-step .timestamp {{
            color: {self.GRUVBOX_COLORS['light4']};
            font-size: 0.75rem;
            float: right;
        }}
        
        .error {{
            background: rgba(251, 73, 52, 0.1);
            border: 1px solid {self.GRUVBOX_COLORS['red']};
            padding: 1rem;
            margin-bottom: 0.5rem;
            border-radius: 4px;
        }}
        
        .error-header {{
            color: {self.GRUVBOX_COLORS['red']};
            font-weight: bold;
            margin-bottom: 0.5rem;
        }}
        
        .footer {{
            text-align: center;
            padding: 1rem;
            color: {self.GRUVBOX_COLORS['light4']};
            font-size: 0.75rem;
            border-top: 1px solid {self.GRUVBOX_COLORS['dark2']};
            margin-top: 1rem;
        }}
        
        .collapsible {{
            max-height: 400px;
            overflow-y: auto;
            transition: max-height 0.3s ease;
        }}
        
        .collapsed {{
            max-height: 0;
            overflow: hidden;
        }}
        
        .json-data {{
            background: {self.GRUVBOX_COLORS['dark0']};
            padding: 1rem;
            border-radius: 4px;
            font-size: 0.8rem;
            overflow-x: auto;
            white-space: pre-wrap;
            color: {self.GRUVBOX_COLORS['aqua']};
        }}
        """
    
    def generate_header_section(self, stats: Dict[str, Any]) -> str:
        """Generate the header section with test info."""
        success_icon = "✅" if stats['success_rate'] == 100 else "⚠️" if stats['success_rate'] > 50 else "❌"
        
        return f"""
        <div class="header">
            <h1>{success_icon} {self.test_name}</h1>
            <div class="subtitle">MCPlaywright Test Report • Generated {self.timestamp}</div>
            <div class="header-stats">
                <span>Duration: {stats['duration']:.2f}s</span> •
                <span>Assertions: {stats['passed_assertions']}/{stats['total_assertions']}</span> •
                <span>Success Rate: {stats['success_rate']:.1f}%</span>
            </div>
        </div>
        """
    
    def generate_status_line(self, stats: Dict[str, Any]) -> str:
        """Generate vim-style status line."""
        return f"NORMAL | MCPlaywright v1.0 | {self.test_name} | {stats['passed_assertions']}/{stats['total_assertions']} passed | {stats['success_rate']:.0f}% success rate"
    
    def generate_status_line_section(self, status_line: str) -> str:
        """Generate status line section."""
        return f'<div class="status-line">{status_line}</div>'
    
    def generate_command_section(self) -> str:
        """Generate command line section."""
        return f'<div class="command-line">python -m testing_framework.run_test --test={self.test_name} --reporter=browser</div>'
    
    def generate_metrics_section(self) -> str:
        """Generate quality metrics section."""
        if not self.data.get('quality_metrics'):
            return ""
        
        cards = ""
        for metric_name, metric_data in self.data['quality_metrics'].items():
            score = metric_data['score']
            percentage = metric_data['percentage']
            
            # Determine quality class
            if score >= 8.5:
                quality_class = "excellent"
            elif score >= 7.0:
                quality_class = "good"
            elif score >= 5.0:
                quality_class = "warning"
            else:
                quality_class = "poor"
            
            cards += f"""
            <div class="metric-card">
                <div class="metric-title">{metric_name.replace('_', ' ').title()}</div>
                <div class="metric-score {quality_class}">{score:.1f}/10</div>
                <div class="progress-bar">
                    <div class="progress-fill {quality_class}" style="width: {percentage:.1f}%"></div>
                </div>
            </div>
            """
        
        return f"""
        <div class="section">
            <div class="section-header" onclick="toggleSection(this)">📊 Quality Metrics</div>
            <div class="section-content">
                <div class="metric-grid">
                    {cards}
                </div>
            </div>
        </div>
        """
    
    def generate_assertions_section(self) -> str:
        """Generate assertions section."""
        if not self.data.get('assertions'):
            return ""
        
        assertions_html = ""
        for assertion in self.data['assertions']:
            status_class = "passed" if assertion['passed'] else "failed"
            
            details = ""
            if assertion.get('expected') is not None:
                details += f"<div>Expected: {assertion['expected']}</div>"
            if assertion.get('actual') is not None:
                details += f"<div>Actual: {assertion['actual']}</div>"
            
            assertions_html += f"""
            <div class="assertion {status_class}">
                <div class="assertion-header">{assertion['description']}</div>
                {details}
            </div>
            """
        
        return f"""
        <div class="section">
            <div class="section-header" onclick="toggleSection(this)">🔍 Assertions ({len(self.data['assertions'])})</div>
            <div class="section-content collapsible">
                {assertions_html}
            </div>
        </div>
        """
    
    def generate_processing_steps_section(self) -> str:
        """Generate processing steps section."""
        if not self.data.get('processing_steps'):
            return ""
        
        steps_html = ""
        for step in self.data['processing_steps']:
            relative_time = step['relative_time']
            steps_html += f"""
            <div class="processing-step">
                <span class="timestamp">+{relative_time:.2f}s</span>
                {step['step']}
            </div>
            """
        
        return f"""
        <div class="section">
            <div class="section-header" onclick="toggleSection(this)">⚙️ Processing Steps ({len(self.data['processing_steps'])})</div>
            <div class="section-content collapsible">
                {steps_html}
            </div>
        </div>
        """
    
    def generate_errors_section(self) -> str:
        """Generate errors section."""
        if not self.data.get('errors'):
            return ""
        
        errors_html = ""
        for error in self.data['errors']:
            errors_html += f"""
            <div class="error">
                <div class="error-header">{error['error_type']}: {error['error_message']}</div>
                {f"<div>Context: {error['context']}</div>" if error.get('context') else ""}
            </div>
            """
        
        return f"""
        <div class="section">
            <div class="section-header" onclick="toggleSection(this)">🚨 Errors ({len(self.data['errors'])})</div>
            <div class="section-content">
                {errors_html}
            </div>
        </div>
        """
    
    def generate_footer_section(self) -> str:
        """Generate footer section."""
        return f"""
        <div class="footer">
            Generated by MCPlaywright Testing Framework v1.0<br>
            Report ID: {self.report_id} • {self.timestamp}
        </div>
        """
    
    def generate_javascript(self) -> str:
        """Generate JavaScript for interactive features."""
        return """
        function toggleSection(header) {
            const content = header.nextElementSibling;
            if (content.classList.contains('collapsed')) {
                content.classList.remove('collapsed');
            } else {
                content.classList.add('collapsed');
            }
        }
        
        // Auto-expand sections with errors
        document.addEventListener('DOMContentLoaded', function() {
            const errorSections = document.querySelectorAll('.section-header');
            errorSections.forEach(header => {
                if (header.textContent.includes('Errors') && !header.textContent.includes('(0)')) {
                    // Keep error sections expanded
                }
            });
        });
        """
    
    async def finalize(self, output_path: Optional[str] = None) -> Dict[str, Any]:
        """Generate final HTML report file."""
        # Generate HTML content
        html_content = self.generate_gruvbox_html_report()
        
        # Determine output path
        if output_path is None:
            filename = f"{self.test_name}_{self.report_id}.html"
            output_path = self.output_dir / filename
        else:
            output_path = Path(output_path)
        
        # Write HTML file
        output_path.write_text(html_content, encoding='utf-8')
        
        # Calculate final stats and quality score
        stats = self.get_summary_stats()
        overall_quality = sum(m['score'] for m in self.data['quality_metrics'].values()) / len(self.data['quality_metrics']) if self.data['quality_metrics'] else 0.0
        
        return {
            'file_path': str(output_path.absolute()),
            'report_id': self.report_id,
            'test_name': self.test_name,
            'success': stats['success_rate'] == 100,
            'quality_score': overall_quality,
            'stats': stats,
            'timestamp': self.timestamp,
            'html_content': html_content
        }