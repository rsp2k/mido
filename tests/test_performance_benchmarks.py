"""
Performance Benchmarking and Regression Testing for Mido
========================================================

Comprehensive performance testing with benchmarks, regression detection,
and detailed timing analysis.
"""

import pytest
import asyncio
import time
import statistics
import gc
from typing import Dict, Any, List, Callable
from pathlib import Path
import tempfile
import tracemalloc

import mido
from testing_framework.reporters.browser_reporter import BrowserTestReporter
from testing_framework.core.test_runner import TestRunner


class PerformanceBenchmarks:
    """Comprehensive performance benchmarking for Mido library."""
    
    def __init__(self):
        self.reporter = BrowserTestReporter("performance_benchmarks_test")
        self.test_runner = TestRunner(self.reporter)
        self.benchmark_results = {}
        self.temp_dir = None
        
    async def setup_benchmark_environment(self):
        """Setup performance testing environment."""
        self.temp_dir = tempfile.mkdtemp()
        
        self.reporter.log_test_start(
            "Performance Benchmarks",
            "Comprehensive performance testing with regression detection"
        )
        
        # Enable memory tracing
        tracemalloc.start()
        
        self.reporter.log_input("temp_directory", str(self.temp_dir), "Temporary directory for test files")
        
    def benchmark_function(self, func: Callable, *args, iterations: int = 100, **kwargs) -> Dict[str, Any]:
        """Benchmark a function with multiple iterations and detailed timing."""
        times = []
        memory_usage = []
        
        # Warm up
        for _ in range(5):
            func(*args, **kwargs)
        
        # Force garbage collection before benchmarking
        gc.collect()
        
        # Actual benchmarking
        for i in range(iterations):
            # Memory snapshot before
            snapshot_before = tracemalloc.take_snapshot()
            
            start_time = time.perf_counter()
            result = func(*args, **kwargs)
            end_time = time.perf_counter()
            
            # Memory snapshot after
            snapshot_after = tracemalloc.take_snapshot()
            
            execution_time = end_time - start_time
            times.append(execution_time)
            
            # Calculate memory difference
            top_stats = snapshot_after.compare_to(snapshot_before, 'lineno')
            if top_stats:
                memory_diff = sum(stat.size_diff for stat in top_stats)
                memory_usage.append(memory_diff)
        
        # Calculate statistics
        avg_time = statistics.mean(times)
        median_time = statistics.median(times)
        std_dev = statistics.stdev(times) if len(times) > 1 else 0
        min_time = min(times)
        max_time = max(times)
        
        avg_memory = statistics.mean(memory_usage) if memory_usage else 0
        
        return {
            'function_name': func.__name__,
            'iterations': iterations,
            'average_time': avg_time,
            'median_time': median_time,
            'standard_deviation': std_dev,
            'min_time': min_time,
            'max_time': max_time,
            'total_time': sum(times),
            'times_per_second': 1.0 / avg_time if avg_time > 0 else float('inf'),
            'average_memory_delta': avg_memory,
            'all_times': times,
            'memory_usage': memory_usage
        }
    
    async def benchmark_midi_file_creation(self):
        """Benchmark MIDI file creation performance."""
        
        def create_simple_midi():
            mid = mido.MidiFile()
            track = mido.MidiTrack()
            mid.tracks.append(track)
            
            for i in range(10):
                track.append(mido.Message('note_on', channel=0, note=60+i, velocity=64, time=32))
                track.append(mido.Message('note_off', channel=0, note=60+i, velocity=64, time=32))
            
            return mid
        
        def create_complex_midi():
            mid = mido.MidiFile()
            
            for track_num in range(4):
                track = mido.MidiTrack()
                mid.tracks.append(track)
                
                # Add meta messages
                track.append(mido.MetaMessage('track_name', name=f'Track {track_num}', time=0))
                track.append(mido.MetaMessage('instrument_name', name='Piano', time=0))
                
                # Add notes
                for i in range(50):
                    track.append(mido.Message('note_on', channel=track_num, note=60+i%12, velocity=64, time=32))
                    track.append(mido.Message('note_off', channel=track_num, note=60+i%12, velocity=64, time=32))
            
            return mid
        
        # Benchmark simple MIDI creation
        simple_results = self.benchmark_function(create_simple_midi, iterations=1000)
        self.benchmark_results['simple_midi_creation'] = simple_results
        
        self.reporter.log_assertion(
            f"Simple MIDI creation performance: {simple_results['average_time']*1000:.2f}ms avg",
            simple_results['average_time'] < 0.01,  # Should be under 10ms
            expected="< 10ms average",
            actual=f"{simple_results['average_time']*1000:.2f}ms"
        )
        
        # Benchmark complex MIDI creation  
        complex_results = self.benchmark_function(create_complex_midi, iterations=100)
        self.benchmark_results['complex_midi_creation'] = complex_results
        
        self.reporter.log_assertion(
            f"Complex MIDI creation performance: {complex_results['average_time']*1000:.2f}ms avg",
            complex_results['average_time'] < 0.1,  # Should be under 100ms
            expected="< 100ms average",
            actual=f"{complex_results['average_time']*1000:.2f}ms"
        )
        
        return simple_results['average_time'] < 0.01 and complex_results['average_time'] < 0.1
    
    async def benchmark_midi_file_io(self):
        """Benchmark MIDI file I/O operations."""
        # Create test files
        test_file_small = Path(self.temp_dir) / "small_test.mid"
        test_file_large = Path(self.temp_dir) / "large_test.mid"
        
        # Create small test file
        small_mid = mido.MidiFile()
        track = mido.MidiTrack()
        small_mid.tracks.append(track)
        for i in range(100):
            track.append(mido.Message('note_on', channel=0, note=60, velocity=64, time=32))
            track.append(mido.Message('note_off', channel=0, note=60, velocity=64, time=32))
        small_mid.save(test_file_small)
        
        # Create large test file
        large_mid = mido.MidiFile()
        for track_num in range(16):
            track = mido.MidiTrack()
            large_mid.tracks.append(track)
            for i in range(1000):
                track.append(mido.Message('note_on', channel=track_num, note=60+i%12, velocity=64, time=32))
                track.append(mido.Message('note_off', channel=track_num, note=60+i%12, velocity=64, time=32))
        large_mid.save(test_file_large)
        
        # Benchmark loading
        load_small_results = self.benchmark_function(mido.MidiFile, test_file_small, iterations=100)
        load_large_results = self.benchmark_function(mido.MidiFile, test_file_large, iterations=10)
        
        self.benchmark_results['load_small_midi'] = load_small_results
        self.benchmark_results['load_large_midi'] = load_large_results
        
        # Benchmark saving
        def save_small_midi():
            small_mid.save(Path(self.temp_dir) / f"save_test_{time.time()}.mid")
        
        def save_large_midi():
            large_mid.save(Path(self.temp_dir) / f"save_large_test_{time.time()}.mid")
        
        save_small_results = self.benchmark_function(save_small_midi, iterations=50)
        save_large_results = self.benchmark_function(save_large_midi, iterations=5)
        
        self.benchmark_results['save_small_midi'] = save_small_results
        self.benchmark_results['save_large_midi'] = save_large_results
        
        # Assertions
        small_load_ok = load_small_results['average_time'] < 0.05  # 50ms
        large_load_ok = load_large_results['average_time'] < 0.5   # 500ms
        small_save_ok = save_small_results['average_time'] < 0.05  # 50ms
        large_save_ok = save_large_results['average_time'] < 0.5   # 500ms
        
        self.reporter.log_assertion(
            f"Small MIDI file loading: {load_small_results['average_time']*1000:.2f}ms avg",
            small_load_ok,
            expected="< 50ms average",
            actual=f"{load_small_results['average_time']*1000:.2f}ms"
        )
        
        self.reporter.log_assertion(
            f"Large MIDI file loading: {load_large_results['average_time']*1000:.2f}ms avg",
            large_load_ok,
            expected="< 500ms average", 
            actual=f"{load_large_results['average_time']*1000:.2f}ms"
        )
        
        self.reporter.log_assertion(
            f"Small MIDI file saving: {save_small_results['average_time']*1000:.2f}ms avg",
            small_save_ok,
            expected="< 50ms average",
            actual=f"{save_small_results['average_time']*1000:.2f}ms"
        )
        
        self.reporter.log_assertion(
            f"Large MIDI file saving: {save_large_results['average_time']*1000:.2f}ms avg",
            large_save_ok,
            expected="< 500ms average",
            actual=f"{save_large_results['average_time']*1000:.2f}ms"
        )
        
        return small_load_ok and large_load_ok and small_save_ok and large_save_ok
    
    async def benchmark_message_processing(self):
        """Benchmark MIDI message creation and processing."""
        
        def create_note_message():
            return mido.Message('note_on', channel=0, note=60, velocity=64, time=32)
        
        def create_sysex_message():
            return mido.Message('sysex', data=[0x41, 0x10, 0x16, 0x12])
        
        def process_message_attributes():
            msg = mido.Message('note_on', channel=0, note=60, velocity=64, time=32)
            return (msg.type, msg.channel, msg.note, msg.velocity, msg.time)
        
        # Benchmark message creation
        note_creation_results = self.benchmark_function(create_note_message, iterations=10000)
        sysex_creation_results = self.benchmark_function(create_sysex_message, iterations=10000)
        processing_results = self.benchmark_function(process_message_attributes, iterations=10000)
        
        self.benchmark_results['note_message_creation'] = note_creation_results
        self.benchmark_results['sysex_message_creation'] = sysex_creation_results
        self.benchmark_results['message_processing'] = processing_results
        
        # Performance assertions
        note_ok = note_creation_results['average_time'] < 0.001   # 1ms
        sysex_ok = sysex_creation_results['average_time'] < 0.001 # 1ms
        processing_ok = processing_results['average_time'] < 0.001 # 1ms
        
        self.reporter.log_assertion(
            f"Note message creation: {note_creation_results['times_per_second']:.0f} ops/sec",
            note_ok,
            expected="> 1000 ops/sec",
            actual=f"{note_creation_results['times_per_second']:.0f} ops/sec"
        )
        
        self.reporter.log_assertion(
            f"SysEx message creation: {sysex_creation_results['times_per_second']:.0f} ops/sec",
            sysex_ok,
            expected="> 1000 ops/sec",
            actual=f"{sysex_creation_results['times_per_second']:.0f} ops/sec"
        )
        
        self.reporter.log_assertion(
            f"Message processing: {processing_results['times_per_second']:.0f} ops/sec",
            processing_ok,
            expected="> 1000 ops/sec",
            actual=f"{processing_results['times_per_second']:.0f} ops/sec"
        )
        
        return note_ok and sysex_ok and processing_ok
    
    async def benchmark_parser_performance(self):
        """Benchmark MIDI parser performance."""
        
        # Create test data
        test_data = bytearray()
        for i in range(1000):
            # Note on message: 144, note, velocity
            test_data.extend([144, 60 + (i % 12), 64])
            # Note off message: 128, note, velocity  
            test_data.extend([128, 60 + (i % 12), 64])
        
        def parse_midi_data():
            parser = mido.Parser()
            messages = []
            for byte in test_data:
                msg = parser.feed_byte(byte)
                if msg:
                    messages.append(msg)
            return messages
        
        def parse_midi_data_bulk():
            parser = mido.Parser()
            return list(parser.feed(test_data))
        
        # Benchmark parsing methods
        byte_by_byte_results = self.benchmark_function(parse_midi_data, iterations=10)
        bulk_parse_results = self.benchmark_function(parse_midi_data_bulk, iterations=100)
        
        self.benchmark_results['parser_byte_by_byte'] = byte_by_byte_results
        self.benchmark_results['parser_bulk'] = bulk_parse_results
        
        # Performance assertions
        byte_ok = byte_by_byte_results['average_time'] < 0.1   # 100ms for 1000 messages
        bulk_ok = bulk_parse_results['average_time'] < 0.01    # 10ms for bulk parsing
        
        self.reporter.log_assertion(
            f"Parser byte-by-byte: {byte_by_byte_results['average_time']*1000:.2f}ms for 1000 messages",
            byte_ok,
            expected="< 100ms for 1000 messages",
            actual=f"{byte_by_byte_results['average_time']*1000:.2f}ms"
        )
        
        self.reporter.log_assertion(
            f"Parser bulk processing: {bulk_parse_results['average_time']*1000:.2f}ms for 1000 messages",
            bulk_ok,
            expected="< 10ms for bulk parsing",
            actual=f"{bulk_parse_results['average_time']*1000:.2f}ms"
        )
        
        return byte_ok and bulk_ok
    
    async def analyze_memory_usage(self):
        """Analyze memory usage patterns."""
        
        def memory_test_large_midi():
            mid = mido.MidiFile()
            for track_num in range(50):
                track = mido.MidiTrack()
                mid.tracks.append(track)
                for i in range(2000):
                    track.append(mido.Message('note_on', channel=0, note=60, velocity=64, time=32))
                    track.append(mido.Message('note_off', channel=0, note=60, velocity=64, time=32))
            return mid
        
        # Memory benchmark
        memory_results = self.benchmark_function(memory_test_large_midi, iterations=3)
        self.benchmark_results['memory_usage_large_midi'] = memory_results
        
        # Memory efficiency check
        avg_memory_mb = memory_results['average_memory_delta'] / (1024 * 1024)
        memory_ok = avg_memory_mb < 50  # Should use less than 50MB for large MIDI
        
        self.reporter.log_assertion(
            f"Large MIDI memory usage: {avg_memory_mb:.2f}MB average",
            memory_ok,
            expected="< 50MB for large MIDI file",
            actual=f"{avg_memory_mb:.2f}MB"
        )
        
        return memory_ok
    
    async def regression_detection(self):
        """Detect performance regressions by comparing to baseline."""
        
        # Define performance baselines (these would be updated based on actual measurements)
        baselines = {
            'simple_midi_creation': 0.005,     # 5ms
            'complex_midi_creation': 0.05,     # 50ms
            'load_small_midi': 0.02,           # 20ms
            'note_message_creation': 0.0001,   # 0.1ms
            'parser_bulk': 0.005               # 5ms
        }
        
        regressions_detected = []
        performance_improvements = []
        
        for benchmark_name, baseline in baselines.items():
            if benchmark_name in self.benchmark_results:
                current_time = self.benchmark_results[benchmark_name]['average_time']
                
                # Calculate percentage difference
                diff_percent = ((current_time - baseline) / baseline) * 100
                
                if diff_percent > 20:  # 20% slower than baseline
                    regressions_detected.append({
                        'benchmark': benchmark_name,
                        'baseline': baseline,
                        'current': current_time,
                        'regression_percent': diff_percent
                    })
                elif diff_percent < -10:  # 10% faster than baseline
                    performance_improvements.append({
                        'benchmark': benchmark_name,
                        'baseline': baseline,
                        'current': current_time,
                        'improvement_percent': abs(diff_percent)
                    })
        
        # Log regression results
        no_regressions = len(regressions_detected) == 0
        
        self.reporter.log_assertion(
            f"No performance regressions detected",
            no_regressions,
            expected="No benchmarks >20% slower than baseline",
            actual=f"{len(regressions_detected)} regressions detected"
        )
        
        if regressions_detected:
            for regression in regressions_detected:
                self.reporter.log_assertion(
                    f"Regression in {regression['benchmark']}: {regression['regression_percent']:.1f}% slower",
                    False,
                    expected=f"<= {regression['baseline']*1000:.1f}ms",
                    actual=f"{regression['current']*1000:.1f}ms"
                )
        
        if performance_improvements:
            for improvement in performance_improvements:
                self.reporter.log_processing_step(
                    f"🚀 Performance improvement in {improvement['benchmark']}: {improvement['improvement_percent']:.1f}% faster"
                )
        
        return no_regressions
    
    async def run_complete_test(self):
        """Run the complete performance benchmark suite."""
        try:
            await self.setup_benchmark_environment()
            
            # Run all benchmark tests
            test_methods = [
                self.benchmark_midi_file_creation,
                self.benchmark_midi_file_io,
                self.benchmark_message_processing,
                self.benchmark_parser_performance,
                self.analyze_memory_usage,
                self.regression_detection
            ]
            
            results = await self.test_runner.run_tests_parallel(test_methods)
            
            # Calculate overall success
            overall_success = all(r['success'] for r in results)
            
            # Add benchmark data to reporter
            self.reporter.add_output('benchmark_results', self.benchmark_results, "Detailed performance benchmark results")
            
            self.reporter.log_test_end(
                overall_success,
                f"Performance Benchmarks completed with {sum(1 for r in results if r['success'])}/{len(results)} tests passing"
            )
            
            # Generate final report
            final_report = await self.reporter.finalize()
            
            return {
                'success': overall_success,
                'report_path': final_report['file_path'],
                'quality_score': final_report['quality_score'],
                'benchmark_results': self.benchmark_results,
                'individual_results': results
            }
            
        except Exception as e:
            self.reporter.log_error(e, "Performance Benchmarks")
            final_report = await self.reporter.finalize()
            return {
                'success': False,
                'error': str(e),
                'report_path': final_report['file_path']
            }
        
        finally:
            tracemalloc.stop()
            # Cleanup temp files
            if self.temp_dir:
                import shutil
                shutil.rmtree(self.temp_dir)


# Main execution function
async def run_performance_benchmarks():
    """Execute performance benchmark suite."""
    test_instance = PerformanceBenchmarks()
    return await test_instance.run_complete_test()


if __name__ == "__main__":
    result = asyncio.run(run_performance_benchmarks())
    print(f"Performance Benchmarks Result: {result['success']}")
    if result.get('report_path'):
        print(f"Report: {result['report_path']}")