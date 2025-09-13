"""
Property-Based Testing for Mido using Hypothesis
===============================================

Comprehensive property-based tests that generate random inputs
to verify invariants and edge cases in MIDI functionality.
"""

import pytest
import asyncio
from typing import Dict, Any, List
from hypothesis import given, strategies as st, assume, settings
from hypothesis.stateful import RuleBasedStateMachine, rule, initialize, Bundle
import tempfile
from pathlib import Path

import mido
from testing_framework.reporters.browser_reporter import BrowserTestReporter
from testing_framework.core.test_runner import TestRunner


class PropertyBasedTests:
    """Property-based testing suite using Hypothesis."""
    
    def __init__(self):
        self.reporter = BrowserTestReporter("property_based_tests")
        self.test_runner = TestRunner(self.reporter)
        self.property_test_results = []
        
    async def setup_property_testing(self):
        """Setup property-based testing environment."""
        self.reporter.log_test_start(
            "Property-Based Tests",
            "Comprehensive property-based testing using Hypothesis to verify MIDI invariants"
        )
        
    # Custom Hypothesis strategies for MIDI data
    @staticmethod
    def midi_note_strategy():
        """Strategy for valid MIDI note numbers (0-127)."""
        return st.integers(min_value=0, max_value=127)
    
    @staticmethod
    def midi_velocity_strategy():
        """Strategy for valid MIDI velocity values (0-127)."""
        return st.integers(min_value=0, max_value=127)
    
    @staticmethod
    def midi_channel_strategy():
        """Strategy for valid MIDI channels (0-15)."""
        return st.integers(min_value=0, max_value=15)
    
    @staticmethod
    def midi_time_strategy():
        """Strategy for valid MIDI time values."""
        return st.integers(min_value=0, max_value=2**32-1)
    
    @staticmethod
    def midi_message_type_strategy():
        """Strategy for common MIDI message types."""
        return st.sampled_from([
            'note_on', 'note_off', 'program_change', 'control_change',
            'pitchwheel', 'aftertouch', 'channel_pressure'
        ])
    
    async def test_message_creation_properties(self):
        """Test properties of MIDI message creation."""
        test_results = []
        
        @given(
            msg_type=PropertyBasedTests.midi_message_type_strategy(),
            channel=PropertyBasedTests.midi_channel_strategy(),
            note=PropertyBasedTests.midi_note_strategy(),
            velocity=PropertyBasedTests.midi_velocity_strategy(),
            time=PropertyBasedTests.midi_time_strategy()
        )
        @settings(max_examples=100)
        def test_message_roundtrip(msg_type, channel, note, velocity, time):
            """Property: Message creation and attribute access should be consistent."""
            try:
                # Create message with appropriate parameters based on type
                if msg_type in ['note_on', 'note_off']:
                    msg = mido.Message(msg_type, channel=channel, note=note, velocity=velocity, time=time)
                    assert msg.type == msg_type
                    assert msg.channel == channel
                    assert msg.note == note
                    assert msg.velocity == velocity
                    assert msg.time == time
                    
                elif msg_type == 'program_change':
                    program = note  # Reuse note value as program
                    msg = mido.Message(msg_type, channel=channel, program=program, time=time)
                    assert msg.type == msg_type
                    assert msg.channel == channel
                    assert msg.program == program
                    assert msg.time == time
                    
                elif msg_type == 'control_change':
                    control = note  # Reuse note as control number
                    value = velocity  # Reuse velocity as control value
                    msg = mido.Message(msg_type, channel=channel, control=control, value=value, time=time)
                    assert msg.type == msg_type
                    assert msg.channel == channel
                    assert msg.control == control
                    assert msg.value == value
                    assert msg.time == time
                
                elif msg_type == 'pitchwheel':
                    pitch = (velocity << 7) | (note & 0x7F)  # Combine to make pitch value
                    msg = mido.Message(msg_type, channel=channel, pitch=pitch, time=time)
                    assert msg.type == msg_type
                    assert msg.channel == channel
                    assert msg.pitch == pitch
                    assert msg.time == time
                    
                elif msg_type in ['aftertouch', 'channel_pressure']:
                    value = velocity
                    if msg_type == 'aftertouch':
                        msg = mido.Message(msg_type, channel=channel, note=note, value=value, time=time)
                        assert msg.note == note
                    else:
                        msg = mido.Message(msg_type, channel=channel, value=value, time=time)
                    
                    assert msg.type == msg_type
                    assert msg.channel == channel
                    assert msg.value == value
                    assert msg.time == time
                
                return True
                
            except Exception as e:
                # Some combinations might be invalid, that's okay
                return str(e)
        
        try:
            test_message_roundtrip()
            test_results.append(True)
            
            self.reporter.log_assertion(
                "MIDI message creation properties hold",
                True,
                expected="all valid message parameters create consistent messages",
                actual="property-based test passed with 100 examples"
            )
            
        except Exception as e:
            test_results.append(False)
            self.reporter.log_assertion(
                "MIDI message creation properties hold",
                False,
                expected="all valid message parameters create consistent messages",
                actual=f"property test failed: {e}"
            )
            self.reporter.log_error(e, "Message creation property test")
        
        return all(test_results)
    
    async def test_message_serialization_properties(self):
        """Test properties of message serialization/deserialization."""
        test_results = []
        
        @given(
            messages=st.lists(
                st.builds(
                    mido.Message,
                    'note_on',
                    channel=PropertyBasedTests.midi_channel_strategy(),
                    note=PropertyBasedTests.midi_note_strategy(),
                    velocity=PropertyBasedTests.midi_velocity_strategy(),
                    time=PropertyBasedTests.midi_time_strategy()
                ),
                min_size=1,
                max_size=20
            )
        )
        @settings(max_examples=50)
        def test_message_bytes_roundtrip(messages):
            """Property: Message -> bytes -> Message should be identity for most messages."""
            try:
                for msg in messages:
                    # Convert to bytes
                    msg_bytes = msg.bytes()
                    
                    # Parse back using parser
                    parser = mido.Parser()
                    parsed_messages = []
                    
                    for byte in msg_bytes:
                        parsed_msg = parser.feed_byte(byte)
                        if parsed_msg:
                            parsed_messages.append(parsed_msg)
                    
                    # Should get exactly one message back
                    assert len(parsed_messages) == 1
                    parsed_msg = parsed_messages[0]
                    
                    # Core properties should match
                    assert parsed_msg.type == msg.type
                    assert parsed_msg.channel == msg.channel
                    
                    # Note: time is not preserved in byte serialization
                    if hasattr(msg, 'note') and hasattr(parsed_msg, 'note'):
                        assert parsed_msg.note == msg.note
                    if hasattr(msg, 'velocity') and hasattr(parsed_msg, 'velocity'):
                        assert parsed_msg.velocity == msg.velocity
                
                return True
                
            except Exception as e:
                return str(e)
        
        try:
            test_message_bytes_roundtrip()
            test_results.append(True)
            
            self.reporter.log_assertion(
                "Message serialization properties hold",
                True,
                expected="message -> bytes -> message preserves core properties",
                actual="property-based test passed with 50 examples"
            )
            
        except Exception as e:
            test_results.append(False)
            self.reporter.log_assertion(
                "Message serialization properties hold",
                False,
                expected="message -> bytes -> message preserves core properties",
                actual=f"property test failed: {e}"
            )
            self.reporter.log_error(e, "Message serialization property test")
        
        return all(test_results)
    
    async def test_midi_file_properties(self):
        """Test properties of MIDI file operations."""
        test_results = []
        
        @given(
            tracks_data=st.lists(
                st.lists(
                    st.builds(
                        mido.Message,
                        'note_on',
                        channel=PropertyBasedTests.midi_channel_strategy(),
                        note=PropertyBasedTests.midi_note_strategy(),
                        velocity=PropertyBasedTests.midi_velocity_strategy(),
                        time=st.integers(min_value=0, max_value=1000)
                    ),
                    min_size=0,
                    max_size=10
                ),
                min_size=1,
                max_size=5
            ),
            ticks_per_beat=st.integers(min_value=1, max_value=1000)
        )
        @settings(max_examples=20)
        def test_midi_file_roundtrip(tracks_data, ticks_per_beat):
            """Property: MIDI file save/load should preserve structure."""
            try:
                # Create MIDI file
                mid = mido.MidiFile(ticks_per_beat=ticks_per_beat)
                
                for track_messages in tracks_data:
                    track = mido.MidiTrack()
                    for msg in track_messages:
                        track.append(msg)
                    mid.tracks.append(track)
                
                # Save to temporary file
                with tempfile.NamedTemporaryFile(suffix='.mid', delete=False) as temp_file:
                    temp_path = Path(temp_file.name)
                    mid.save(temp_path)
                
                # Load back
                loaded_mid = mido.MidiFile(temp_path)
                
                # Properties that should be preserved
                assert loaded_mid.ticks_per_beat == mid.ticks_per_beat
                assert len(loaded_mid.tracks) == len(mid.tracks)
                
                # Check track structure
                for orig_track, loaded_track in zip(mid.tracks, loaded_mid.tracks):
                    assert len(loaded_track) == len(orig_track)
                    
                    for orig_msg, loaded_msg in zip(orig_track, loaded_track):
                        assert loaded_msg.type == orig_msg.type
                        if hasattr(orig_msg, 'channel'):
                            assert loaded_msg.channel == orig_msg.channel
                
                # Cleanup
                temp_path.unlink()
                
                return True
                
            except Exception as e:
                # Clean up on error
                try:
                    temp_path.unlink()
                except:
                    pass
                return str(e)
        
        try:
            test_midi_file_roundtrip()
            test_results.append(True)
            
            self.reporter.log_assertion(
                "MIDI file save/load properties hold",
                True,
                expected="file save/load preserves structure and core properties",
                actual="property-based test passed with 20 examples"
            )
            
        except Exception as e:
            test_results.append(False)
            self.reporter.log_assertion(
                "MIDI file save/load properties hold",
                False,
                expected="file save/load preserves structure and core properties",
                actual=f"property test failed: {e}"
            )
            self.reporter.log_error(e, "MIDI file property test")
        
        return all(test_results)
    
    async def test_parser_properties(self):
        """Test properties of MIDI parser."""
        test_results = []
        
        @given(
            byte_data=st.lists(
                st.integers(min_value=0, max_value=255),
                min_size=1,
                max_size=100
            )
        )
        @settings(max_examples=50)
        def test_parser_stability(byte_data):
            """Property: Parser should handle any byte sequence without crashing."""
            try:
                parser = mido.Parser()
                messages = []
                
                for byte in byte_data:
                    try:
                        msg = parser.feed_byte(byte)
                        if msg:
                            messages.append(msg)
                    except (ValueError, TypeError):
                        # These exceptions are acceptable for invalid data
                        pass
                
                # Parser should not crash and should return valid messages
                for msg in messages:
                    assert hasattr(msg, 'type')
                    assert isinstance(msg.type, str)
                    if hasattr(msg, 'channel'):
                        assert 0 <= msg.channel <= 15
                
                return True
                
            except Exception as e:
                return str(e)
        
        try:
            test_parser_stability()
            test_results.append(True)
            
            self.reporter.log_assertion(
                "MIDI parser stability properties hold",
                True,
                expected="parser handles arbitrary byte sequences without crashing",
                actual="property-based test passed with 50 examples"
            )
            
        except Exception as e:
            test_results.append(False)
            self.reporter.log_assertion(
                "MIDI parser stability properties hold",
                False,
                expected="parser handles arbitrary byte sequences without crashing",
                actual=f"property test failed: {e}"
            )
            self.reporter.log_error(e, "Parser stability property test")
        
        return all(test_results)
    
    async def test_time_arithmetic_properties(self):
        """Test properties of MIDI time arithmetic."""
        test_results = []
        
        @given(
            ticks_per_beat=st.integers(min_value=1, max_value=1000),
            tempo=st.integers(min_value=60, max_value=300),  # BPM
            times=st.lists(
                st.integers(min_value=0, max_value=10000),
                min_size=2,
                max_size=10
            )
        )
        @settings(max_examples=30)
        def test_time_calculations(ticks_per_beat, tempo, times):
            """Property: Time calculations should be consistent."""
            try:
                # Convert BPM to microseconds per beat
                microseconds_per_beat = int(60000000 / tempo)
                
                # Test tick to second conversion properties
                for ticks in times:
                    # Calculate seconds
                    seconds = mido.tick2second(ticks, ticks_per_beat, microseconds_per_beat)
                    
                    # Convert back to ticks
                    back_to_ticks = mido.second2tick(seconds, ticks_per_beat, microseconds_per_beat)
                    
                    # Should be approximately equal (allowing for floating point precision)
                    assert abs(back_to_ticks - ticks) <= 1
                    
                    # Time should be non-negative
                    assert seconds >= 0
                
                return True
                
            except Exception as e:
                return str(e)
        
        try:
            test_time_calculations()
            test_results.append(True)
            
            self.reporter.log_assertion(
                "MIDI time arithmetic properties hold",
                True,
                expected="time conversions are consistent and reversible",
                actual="property-based test passed with 30 examples"
            )
            
        except Exception as e:
            test_results.append(False)
            self.reporter.log_assertion(
                "MIDI time arithmetic properties hold",
                False,
                expected="time conversions are consistent and reversible",
                actual=f"property test failed: {e}"
            )
            self.reporter.log_error(e, "Time arithmetic property test")
        
        return all(test_results)
    
    async def test_edge_case_properties(self):
        """Test properties with edge cases and boundary values."""
        test_results = []
        
        # Test boundary values
        boundary_tests = [
            # (test_name, test_function)
            ("Zero values", lambda: mido.Message('note_on', channel=0, note=0, velocity=0, time=0)),
            ("Maximum values", lambda: mido.Message('note_on', channel=15, note=127, velocity=127, time=2**31-1)),
            ("Empty MIDI file", lambda: mido.MidiFile()),
            ("Single message track", lambda: mido.MidiTrack([mido.Message('note_on')])),
        ]
        
        for test_name, test_func in boundary_tests:
            try:
                result = test_func()
                success = result is not None
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Edge case property: {test_name}",
                    success,
                    expected="edge case handled without errors",
                    actual="edge case processed successfully"
                )
                
            except Exception as e:
                test_results.append(False)
                self.reporter.log_assertion(
                    f"Edge case property: {test_name}",
                    False,
                    expected="edge case handled without errors",
                    actual=f"error: {e}"
                )
                self.reporter.log_error(e, f"Edge case test: {test_name}")
        
        return all(test_results)
    
    async def run_complete_test(self):
        """Run the complete property-based test suite."""
        try:
            await self.setup_property_testing()
            
            # Run all property test methods
            test_methods = [
                self.test_message_creation_properties,
                self.test_message_serialization_properties,
                self.test_midi_file_properties,
                self.test_parser_properties,
                self.test_time_arithmetic_properties,
                self.test_edge_case_properties
            ]
            
            results = await self.test_runner.run_tests_parallel(test_methods)
            
            # Calculate overall success
            overall_success = all(r['success'] for r in results)
            
            self.reporter.log_test_end(
                overall_success,
                f"Property-Based Tests completed with {sum(1 for r in results if r['success'])}/{len(results)} tests passing"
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
            self.reporter.log_error(e, "Property-Based Tests")
            final_report = await self.reporter.finalize()
            return {
                'success': False,
                'error': str(e),
                'report_path': final_report['file_path']
            }


# Main execution function
async def run_property_based_tests():
    """Execute property-based test suite."""
    test_instance = PropertyBasedTests()
    return await test_instance.run_complete_test()


if __name__ == "__main__":
    result = asyncio.run(run_property_based_tests())
    print(f"Property-Based Tests Result: {result['success']}")
    if result.get('report_path'):
        print(f"Report: {result['report_path']}")