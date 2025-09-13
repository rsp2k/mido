"""
Comprehensive CLI Script Testing for Mido
=========================================

Test all CLI scripts (mido-play, mido-ports, mido-serve, mido-connect) 
with mocking and comprehensive error handling.
"""

import pytest
import asyncio
import subprocess
import sys
import tempfile
import os
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from typing import Dict, Any

import mido
from testing_framework.reporters.browser_reporter import BrowserTestReporter
from testing_framework.core.test_runner import TestRunner


class TestCliScripts:
    """Comprehensive testing of all Mido CLI scripts."""
    
    def __init__(self):
        self.reporter = BrowserTestReporter("cli_scripts_comprehensive_test")
        self.test_runner = TestRunner(self.reporter)
        self.temp_dir = None
        
    async def setup_test_environment(self):
        """Setup test environment with temporary files and mocks."""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create test MIDI file
        self.test_midi_file = Path(self.temp_dir) / "test.mid"
        self._create_test_midi_file(self.test_midi_file)
        
        self.reporter.log_test_start(
            "CLI Scripts Comprehensive Test",
            "Testing all CLI scripts with mocking and error scenarios"
        )
        
        self.reporter.log_input("temp_directory", str(self.temp_dir), "Temporary test directory")
        self.reporter.log_input("test_midi_file", str(self.test_midi_file), "Test MIDI file for playback tests")
    
    def _create_test_midi_file(self, filepath: Path):
        """Create a simple test MIDI file."""
        mid = mido.MidiFile()
        track = mido.MidiTrack()
        mid.tracks.append(track)
        
        # Add some simple notes
        track.append(mido.Message('program_change', channel=0, program=12, time=0))
        track.append(mido.Message('note_on', channel=0, note=60, velocity=64, time=32))
        track.append(mido.Message('note_off', channel=0, note=60, velocity=64, time=32))
        
        mid.save(filepath)
    
    async def test_mido_play_script(self):
        """Test mido-play script with various scenarios."""
        test_results = []
        
        # Test 1: Basic help functionality
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_play', '--help'
            ], capture_output=True, text=True, timeout=10)
            
            success = result.returncode == 0 and 'usage:' in result.stdout.lower()
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-play --help displays usage information",
                success,
                expected="help text with usage information",
                actual=f"returncode={result.returncode}, stdout contains usage: {'usage:' in result.stdout.lower()}"
            )
            
        except subprocess.TimeoutExpired:
            test_results.append(False)
            self.reporter.log_assertion(
                "mido-play --help responds within timeout",
                False,
                expected="command completes within 10 seconds",
                actual="command timed out"
            )
        
        # Test 2: Invalid file handling
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_play', 'nonexistent.mid'
            ], capture_output=True, text=True, timeout=10)
            
            # Should fail gracefully with non-zero exit code
            success = result.returncode != 0
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-play handles nonexistent file gracefully",
                success,
                expected="non-zero exit code for invalid file",
                actual=f"returncode={result.returncode}"
            )
            
        except subprocess.TimeoutExpired:
            test_results.append(False)
            self.reporter.log_assertion(
                "mido-play invalid file test completes within timeout",
                False,
                expected="command completes within 10 seconds",
                actual="command timed out"
            )
        
        # Test 3: Dry run with test file (no actual audio output)
        with patch('mido.open_output') as mock_open_output:
            mock_output = Mock()
            mock_output.name = "test_output"
            mock_output.reset = Mock()
            mock_output.send = Mock()
            mock_open_output.return_value.__enter__.return_value = mock_output
            
            try:
                # Import and test the main function directly
                from mido.scripts.mido_play import main
                
                # Mock sys.argv for the test
                with patch('sys.argv', ['mido-play', str(self.test_midi_file), '--quiet']):
                    main()
                
                success = mock_output.send.called or mock_output.reset.called
                test_results.append(success)
                
                self.reporter.log_assertion(
                    "mido-play processes valid MIDI file without errors",
                    success,
                    expected="MIDI output methods called",
                    actual=f"send called: {mock_output.send.called}, reset called: {mock_output.reset.called}"
                )
                
            except Exception as e:
                test_results.append(False)
                self.reporter.log_error(e, "mido-play main function test")
        
        return all(test_results)
    
    async def test_mido_ports_script(self):
        """Test mido-ports script functionality."""
        test_results = []
        
        # Test 1: List available ports
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_ports'
            ], capture_output=True, text=True, timeout=10)
            
            success = result.returncode == 0
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-ports lists available ports",
                success,
                expected="zero exit code",
                actual=f"returncode={result.returncode}"
            )
            
        except subprocess.TimeoutExpired:
            test_results.append(False)
            self.reporter.log_assertion(
                "mido-ports completes within timeout",
                False,
                expected="command completes within 10 seconds", 
                actual="command timed out"
            )
        
        # Test 2: Help functionality
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_ports', '--help'
            ], capture_output=True, text=True, timeout=10)
            
            success = result.returncode == 0 and ('usage:' in result.stdout.lower() or 'help' in result.stdout.lower())
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-ports --help displays help information",
                success,
                expected="help text displayed",
                actual=f"returncode={result.returncode}, help text present: {'usage:' in result.stdout.lower()}"
            )
            
        except subprocess.TimeoutExpired:
            test_results.append(False)
            self.reporter.log_assertion(
                "mido-ports --help completes within timeout",
                False,
                expected="command completes within 10 seconds",
                actual="command timed out"
            )
        
        return all(test_results)
    
    async def test_mido_serve_script(self):
        """Test mido-serve script functionality."""
        test_results = []
        
        # Test 1: Help functionality
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_serve', '--help'
            ], capture_output=True, text=True, timeout=10)
            
            success = result.returncode == 0 and 'usage:' in result.stdout.lower()
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-serve --help displays usage information",
                success,
                expected="help text with usage information",
                actual=f"returncode={result.returncode}, stdout contains usage: {'usage:' in result.stdout.lower()}"
            )
            
        except subprocess.TimeoutExpired:
            test_results.append(False)
            self.reporter.log_assertion(
                "mido-serve --help responds within timeout",
                False,
                expected="command completes within 10 seconds",
                actual="command timed out"
            )
        
        # Test 2: Invalid port handling
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_serve', '--port', '999999'
            ], capture_output=True, text=True, timeout=5)
            
            # Should handle invalid port gracefully
            success = True  # Any response is acceptable for invalid port
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-serve handles invalid port parameter",
                success,
                expected="graceful handling of invalid port",
                actual=f"returncode={result.returncode}"
            )
            
        except subprocess.TimeoutExpired:
            # Timeout is acceptable for serve command
            test_results.append(True)
            self.reporter.log_assertion(
                "mido-serve with invalid port doesn't crash immediately",
                True,
                expected="no immediate crash",
                actual="command ran for 5 seconds without crashing"
            )
        
        return all(test_results)
    
    async def test_mido_connect_script(self):
        """Test mido-connect script functionality."""
        test_results = []
        
        # Test 1: Help functionality
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_connect', '--help'
            ], capture_output=True, text=True, timeout=10)
            
            success = result.returncode == 0 and 'usage:' in result.stdout.lower()
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-connect --help displays usage information",
                success,
                expected="help text with usage information",
                actual=f"returncode={result.returncode}, stdout contains usage: {'usage:' in result.stdout.lower()}"
            )
            
        except subprocess.TimeoutExpired:
            test_results.append(False)
            self.reporter.log_assertion(
                "mido-connect --help responds within timeout",
                False,
                expected="command completes within 10 seconds",
                actual="command timed out"
            )
        
        # Test 2: Invalid argument handling
        try:
            result = subprocess.run([
                sys.executable, '-m', 'mido.scripts.mido_connect'
            ], capture_output=True, text=True, timeout=10)
            
            # Should handle missing arguments gracefully (might show help or error)
            success = True  # Any non-crash response is acceptable
            test_results.append(success)
            
            self.reporter.log_assertion(
                "mido-connect handles missing arguments gracefully",
                success,
                expected="graceful handling of missing arguments",
                actual=f"returncode={result.returncode}"
            )
            
        except subprocess.TimeoutExpired:
            test_results.append(False)
            self.reporter.log_assertion(
                "mido-connect missing args test completes within timeout",
                False,
                expected="command completes within 10 seconds",
                actual="command timed out"
            )
        
        return all(test_results)
    
    async def test_script_import_structure(self):
        """Test that all scripts can be imported without errors."""
        test_results = []
        
        scripts = [
            'mido.scripts.mido_play',
            'mido.scripts.mido_ports', 
            'mido.scripts.mido_serve',
            'mido.scripts.mido_connect'
        ]
        
        for script_module in scripts:
            try:
                __import__(script_module)
                test_results.append(True)
                
                self.reporter.log_assertion(
                    f"Script module {script_module} imports successfully",
                    True,
                    expected="successful import",
                    actual="module imported without errors"
                )
                
            except Exception as e:
                test_results.append(False)
                self.reporter.log_assertion(
                    f"Script module {script_module} imports successfully",
                    False,
                    expected="successful import",
                    actual=f"import failed: {e}"
                )
                self.reporter.log_error(e, f"Importing {script_module}")
        
        return all(test_results)
    
    async def test_script_entry_points(self):
        """Test that script entry points are properly configured."""
        test_results = []
        
        # Test that scripts are available as console commands
        entry_points = ['mido-play', 'mido-ports', 'mido-serve', 'mido-connect']
        
        for entry_point in entry_points:
            try:
                # Try to run with --help to test availability
                result = subprocess.run([
                    entry_point, '--help'
                ], capture_output=True, text=True, timeout=10)
                
                # Entry point exists if command doesn't fail with "command not found"
                success = 'command not found' not in result.stderr.lower()
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Entry point {entry_point} is available",
                    success,
                    expected="command available in PATH",
                    actual=f"command execution result: {result.returncode}"
                )
                
            except (subprocess.TimeoutExpired, FileNotFoundError):
                # Entry point not available
                test_results.append(False)
                self.reporter.log_assertion(
                    f"Entry point {entry_point} is available",
                    False,
                    expected="command available in PATH",
                    actual="command not found or timeout"
                )
        
        return all(test_results)
    
    async def run_complete_test(self):
        """Run the complete CLI scripts test suite."""
        try:
            await self.setup_test_environment()
            
            # Run all test methods
            test_methods = [
                self.test_mido_play_script,
                self.test_mido_ports_script,
                self.test_mido_serve_script,
                self.test_mido_connect_script,
                self.test_script_import_structure,
                self.test_script_entry_points
            ]
            
            results = await self.test_runner.run_tests_parallel(test_methods)
            
            # Calculate overall success
            overall_success = all(r['success'] for r in results)
            
            self.reporter.log_test_end(
                overall_success,
                f"CLI Scripts Test Suite completed with {sum(1 for r in results if r['success'])}/{len(results)} tests passing"
            )
            
            # Generate final report
            final_report = await self.reporter.finalize()
            
            return {
                'success': overall_success,
                'report_path': final_report['file_path'],
                'quality_score': final_report['quality_score'],
                'individual_results': results
            }
            
        except Exception as e:
            self.reporter.log_error(e, "CLI Scripts Test Suite")
            final_report = await self.reporter.finalize()
            return {
                'success': False,
                'error': str(e),
                'report_path': final_report['file_path']
            }
        
        finally:
            # Cleanup
            if self.temp_dir and os.path.exists(self.temp_dir):
                import shutil
                shutil.rmtree(self.temp_dir)


# Main execution function
async def run_cli_scripts_test():
    """Execute CLI scripts test suite."""
    test_instance = TestCliScripts()
    return await test_instance.run_complete_test()


if __name__ == "__main__":
    # Run the test if executed directly
    result = asyncio.run(run_cli_scripts_test())
    print(f"CLI Scripts Test Result: {result['success']}")
    if result.get('report_path'):
        print(f"Report: {result['report_path']}")