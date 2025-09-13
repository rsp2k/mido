"""
SQLite Database Manager for Test History Tracking
=================================================

Manage test report storage and analytics with SQLite integration.
"""

import sqlite3
import json
import time
import random
from typing import Dict, Any, List, Optional
from pathlib import Path


class DatabaseManager:
    """Manage SQLite database for test history tracking and analytics."""
    
    def __init__(self, db_path: str = "mcplaywright_test_registry.db"):
        self.db_path = db_path
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database schema if it doesn't exist."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create test reports table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id TEXT UNIQUE NOT NULL,
                test_name TEXT NOT NULL,
                test_type TEXT NOT NULL,
                timestamp REAL NOT NULL,
                duration REAL NOT NULL,
                success BOOLEAN NOT NULL,
                quality_score REAL NOT NULL,
                file_path TEXT,
                metadata_json TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create quality metrics table for detailed tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quality_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id TEXT NOT NULL,
                metric_name TEXT NOT NULL,
                metric_score REAL NOT NULL,
                metric_description TEXT,
                FOREIGN KEY (report_id) REFERENCES test_reports (report_id)
            )
        """)
        
        # Create test assertions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_assertions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                report_id TEXT NOT NULL,
                assertion_description TEXT NOT NULL,
                passed BOOLEAN NOT NULL,
                expected_value TEXT,
                actual_value TEXT,
                assertion_timestamp REAL NOT NULL,
                FOREIGN KEY (report_id) REFERENCES test_reports (report_id)
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_test_reports_timestamp ON test_reports(timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_test_reports_test_name ON test_reports(test_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_quality_metrics_report_id ON quality_metrics(report_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_test_assertions_report_id ON test_assertions(report_id)")
        
        conn.commit()
        conn.close()
    
    def register_test_report(self, report_data: Dict[str, Any]) -> str:
        """Register test report and return unique ID."""
        report_id = f"test_{int(time.time())}_{random.randint(1000, 9999)}"
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Insert main test report
            cursor.execute("""
                INSERT INTO test_reports 
                (report_id, test_name, test_type, timestamp, duration, 
                 success, quality_score, file_path, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                report_id,
                report_data["test_name"],
                report_data.get("test_type", "unknown"),
                report_data["timestamp"],
                report_data["duration"],
                report_data["success"],
                report_data["quality_score"],
                report_data.get("file_path", ""),
                json.dumps(report_data.get("metadata", {}))
            ))
            
            # Insert quality metrics if available
            if "quality_metrics" in report_data:
                for metric_name, metric_info in report_data["quality_metrics"].items():
                    cursor.execute("""
                        INSERT INTO quality_metrics 
                        (report_id, metric_name, metric_score, metric_description)
                        VALUES (?, ?, ?, ?)
                    """, (
                        report_id,
                        metric_name,
                        metric_info.get("score", 0.0),
                        metric_info.get("description", "")
                    ))
            
            # Insert assertions if available
            if "assertions" in report_data:
                for assertion in report_data["assertions"]:
                    cursor.execute("""
                        INSERT INTO test_assertions 
                        (report_id, assertion_description, passed, expected_value, 
                         actual_value, assertion_timestamp)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        report_id,
                        assertion.get("description", ""),
                        assertion.get("passed", False),
                        str(assertion.get("expected", "")),
                        str(assertion.get("actual", "")),
                        assertion.get("timestamp", time.time())
                    ))
            
            conn.commit()
            return report_id
            
        except sqlite3.Error as e:
            conn.rollback()
            raise Exception(f"Database error: {e}")
        finally:
            conn.close()
    
    def get_test_history(self, test_name: Optional[str] = None, 
                        limit: int = 50) -> List[Dict[str, Any]]:
        """Get test execution history."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if test_name:
            cursor.execute("""
                SELECT * FROM test_reports 
                WHERE test_name = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (test_name, limit))
        else:
            cursor.execute("""
                SELECT * FROM test_reports 
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
        
        columns = [description[0] for description in cursor.description]
        results = []
        
        for row in cursor.fetchall():
            result = dict(zip(columns, row))
            # Parse metadata JSON
            if result['metadata_json']:
                try:
                    result['metadata'] = json.loads(result['metadata_json'])
                except json.JSONDecodeError:
                    result['metadata'] = {}
            results.append(result)
        
        conn.close()
        return results
    
    def get_quality_trends(self, test_name: Optional[str] = None, 
                          days: int = 30) -> Dict[str, Any]:
        """Get quality score trends over time."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cutoff_time = time.time() - (days * 24 * 60 * 60)
        
        if test_name:
            cursor.execute("""
                SELECT timestamp, quality_score, success 
                FROM test_reports 
                WHERE test_name = ? AND timestamp > ?
                ORDER BY timestamp ASC
            """, (test_name, cutoff_time))
        else:
            cursor.execute("""
                SELECT timestamp, quality_score, success 
                FROM test_reports 
                WHERE timestamp > ?
                ORDER BY timestamp ASC
            """, (cutoff_time,))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            return {
                'trend_data': [],
                'average_quality': 0.0,
                'success_rate': 0.0,
                'total_tests': 0
            }
        
        trend_data = []
        quality_scores = []
        successes = 0
        
        for timestamp, quality_score, success in results:
            trend_data.append({
                'timestamp': timestamp,
                'quality_score': quality_score,
                'success': success
            })
            quality_scores.append(quality_score)
            if success:
                successes += 1
        
        return {
            'trend_data': trend_data,
            'average_quality': sum(quality_scores) / len(quality_scores),
            'success_rate': (successes / len(results)) * 100,
            'total_tests': len(results)
        }
    
    def get_performance_analytics(self) -> Dict[str, Any]:
        """Get comprehensive performance analytics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get overall statistics
        cursor.execute("""
            SELECT 
                COUNT(*) as total_tests,
                AVG(duration) as avg_duration,
                AVG(quality_score) as avg_quality,
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful_tests
            FROM test_reports
        """)
        
        overall_stats = cursor.fetchone()
        
        # Get test type breakdown
        cursor.execute("""
            SELECT 
                test_type,
                COUNT(*) as count,
                AVG(quality_score) as avg_quality,
                AVG(duration) as avg_duration
            FROM test_reports
            GROUP BY test_type
            ORDER BY count DESC
        """)
        
        test_type_stats = cursor.fetchall()
        
        # Get recent trends (last 7 days)
        cutoff_time = time.time() - (7 * 24 * 60 * 60)
        cursor.execute("""
            SELECT 
                DATE(datetime(timestamp, 'unixepoch')) as test_date,
                COUNT(*) as daily_tests,
                AVG(quality_score) as daily_avg_quality
            FROM test_reports
            WHERE timestamp > ?
            GROUP BY test_date
            ORDER BY test_date
        """, (cutoff_time,))
        
        daily_trends = cursor.fetchall()
        
        conn.close()
        
        return {
            'overall_statistics': {
                'total_tests': overall_stats[0] or 0,
                'average_duration': overall_stats[1] or 0.0,
                'average_quality': overall_stats[2] or 0.0,
                'success_rate': ((overall_stats[3] or 0) / (overall_stats[0] or 1)) * 100
            },
            'test_type_breakdown': [
                {
                    'test_type': row[0],
                    'count': row[1],
                    'avg_quality': row[2],
                    'avg_duration': row[3]
                }
                for row in test_type_stats
            ],
            'daily_trends': [
                {
                    'date': row[0],
                    'test_count': row[1],
                    'avg_quality': row[2]
                }
                for row in daily_trends
            ]
        }
    
    def cleanup_old_reports(self, days_to_keep: int = 90):
        """Clean up old test reports to maintain database size."""
        cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get report IDs to delete
        cursor.execute("SELECT report_id FROM test_reports WHERE timestamp < ?", (cutoff_time,))
        old_report_ids = [row[0] for row in cursor.fetchall()]
        
        if old_report_ids:
            # Delete related records
            placeholders = ','.join('?' * len(old_report_ids))
            
            cursor.execute(f"DELETE FROM test_assertions WHERE report_id IN ({placeholders})", old_report_ids)
            cursor.execute(f"DELETE FROM quality_metrics WHERE report_id IN ({placeholders})", old_report_ids)
            cursor.execute(f"DELETE FROM test_reports WHERE report_id IN ({placeholders})", old_report_ids)
            
            conn.commit()
        
        conn.close()
        return len(old_report_ids)
    
    def export_test_data(self, output_path: str, test_name: Optional[str] = None):
        """Export test data to JSON file for analysis."""
        history = self.get_test_history(test_name, limit=1000)
        analytics = self.get_performance_analytics()
        
        export_data = {
            'export_timestamp': time.time(),
            'test_history': history,
            'analytics': analytics,
            'database_stats': {
                'total_reports': len(history),
                'database_path': self.db_path
            }
        }
        
        Path(output_path).write_text(json.dumps(export_data, indent=2), encoding='utf-8')
        return output_path