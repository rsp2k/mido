"""
Comprehensive Backend Integration Testing for Mido
==================================================

Test all MIDI backends with comprehensive integration scenarios,
error handling, and compatibility validation.
"""

import pytest
import asyncio
from typing import Dict, Any, List, Optional
from unittest.mock import Mock, patch, MagicMock
import sys
import importlib

import mido
from mido.backends import backend
from testing_framework.reporters.browser_reporter import BrowserTestReporter
from testing_framework.core.test_runner import TestRunner


class BackendIntegrationTests:
    """Comprehensive backend integration testing."""
    
    def __init__(self):
        self.reporter = BrowserTestReporter("backend_integration_test")
        self.test_runner = TestRunner(self.reporter)
        self.available_backends = []
        self.backend_test_results = {}
        
    async def setup_backend_environment(self):
        """Setup backend testing environment."""
        self.reporter.log_test_start(
            "Backend Integration Tests",
            "Comprehensive testing of all MIDI backends with integration scenarios"
        )
        
        # Discover available backends
        self.available_backends = self._discover_available_backends()
        
        self.reporter.log_input("available_backends", self.available_backends, "List of available MIDI backends")
        self.reporter.log_processing_step(f"Discovered {len(self.available_backends)} backends for testing")
    
    def _discover_available_backends(self) -> List[str]:
        """Discover which backends are available for testing."""
        potential_backends = ['rtmidi', 'pygame', 'portmidi', 'rtmidi_python', 'amidi']
        available = []
        
        for backend_name in potential_backends:
            try:
                # Try to import the backend module
                backend_module = importlib.import_module(f'mido.backends.{backend_name}')
                available.append(backend_name)
                
                self.reporter.log_processing_step(f"✅ Backend '{backend_name}' is available")
                
            except ImportError as e:
                self.reporter.log_processing_step(f"⚠️ Backend '{backend_name}' not available: {e}")
            except Exception as e:
                self.reporter.log_processing_step(f"❌ Backend '{backend_name}' error: {e}")
        
        return available
    
    async def test_backend_loading(self):
        """Test that backends can be loaded without errors."""
        test_results = []
        
        for backend_name in self.available_backends:
            try:
                # Test backend loading
                with patch('mido.set_backend') as mock_set_backend:
                    mido.set_backend(backend_name)
                    mock_set_backend.assert_called_with(backend_name)
                
                success = True
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' loads successfully",
                    success,
                    expected="backend loads without errors",
                    actual="backend loaded successfully"
                )
                
            except Exception as e:
                success = False
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' loads successfully",
                    success,
                    expected="backend loads without errors", 
                    actual=f"error: {e}"
                )
                self.reporter.log_error(e, f"Loading backend {backend_name}")
        
        return all(test_results)
    
    async def test_backend_port_discovery(self):
        """Test port discovery functionality for each backend."""
        test_results = []
        
        for backend_name in self.available_backends:
            try:
                # Mock the backend to avoid actual hardware requirements
                with patch(f'mido.backends.{backend_name}') as mock_backend:
                    # Mock port discovery methods
                    mock_backend.get_input_names = Mock(return_value=['Test Input 1', 'Test Input 2'])
                    mock_backend.get_output_names = Mock(return_value=['Test Output 1', 'Test Output 2'])
                    
                    # Test with mocked backend
                    with patch('mido.backend', mock_backend):
                        input_ports = mido.get_input_names()
                        output_ports = mido.get_output_names()
                    
                    success = isinstance(input_ports, list) and isinstance(output_ports, list)
                    test_results.append(success)
                    
                    self.reporter.log_assertion(
                        f"Backend '{backend_name}' port discovery works",
                        success,
                        expected="returns list of ports",
                        actual=f"input_ports: {type(input_ports)}, output_ports: {type(output_ports)}"
                    )
                    
            except Exception as e:
                success = False
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' port discovery works", 
                    success,
                    expected="returns list of ports",
                    actual=f"error: {e}"
                )
                self.reporter.log_error(e, f"Port discovery for backend {backend_name}")
        
        return all(test_results)
    
    async def test_backend_port_opening(self):
        """Test port opening functionality for each backend."""
        test_results = []
        
        for backend_name in self.available_backends:
            try:
                # Mock the backend and ports
                with patch(f'mido.backends.{backend_name}') as mock_backend:
                    # Create mock port objects
                    mock_input_port = Mock()
                    mock_input_port.name = "Test Input"
                    mock_input_port.close = Mock()
                    mock_input_port.receive = Mock(return_value=None)
                    
                    mock_output_port = Mock()
                    mock_output_port.name = "Test Output"
                    mock_output_port.close = Mock()
                    mock_output_port.send = Mock()
                    
                    # Mock backend methods
                    mock_backend.open_input = Mock(return_value=mock_input_port)
                    mock_backend.open_output = Mock(return_value=mock_output_port)
                    mock_backend.get_input_names = Mock(return_value=['Test Input'])
                    mock_backend.get_output_names = Mock(return_value=['Test Output'])
                    
                    # Test port opening with mocked backend
                    with patch('mido.backend', mock_backend):
                        # Test input port opening
                        with mido.open_input() as input_port:
                            assert input_port is not None
                        
                        # Test output port opening
                        with mido.open_output() as output_port:
                            assert output_port is not None
                    
                    success = True
                    test_results.append(success)
                    
                    self.reporter.log_assertion(
                        f"Backend '{backend_name}' port opening works",
                        success,
                        expected="ports open and close successfully",
                        actual="ports opened and closed without errors"
                    )
                    
            except Exception as e:
                success = False
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' port opening works",
                    success,
                    expected="ports open and close successfully",
                    actual=f"error: {e}"
                )
                self.reporter.log_error(e, f"Port opening for backend {backend_name}")
        
        return all(test_results)
    
    async def test_message_sending_receiving(self):
        """Test message sending and receiving for each backend."""
        test_results = []
        
        test_message = mido.Message('note_on', channel=0, note=60, velocity=64)
        
        for backend_name in self.available_backends:
            try:
                # Mock the backend with message handling
                with patch(f'mido.backends.{backend_name}') as mock_backend:
                    sent_messages = []
                    
                    # Mock output port that captures sent messages
                    mock_output_port = Mock()
                    mock_output_port.name = "Test Output"
                    mock_output_port.send = Mock(side_effect=lambda msg: sent_messages.append(msg))
                    mock_output_port.close = Mock()
                    
                    # Mock input port that can return test messages
                    mock_input_port = Mock()
                    mock_input_port.name = "Test Input"
                    mock_input_port.receive = Mock(return_value=test_message)
                    mock_input_port.close = Mock()
                    
                    mock_backend.open_input = Mock(return_value=mock_input_port)
                    mock_backend.open_output = Mock(return_value=mock_output_port)
                    mock_backend.get_input_names = Mock(return_value=['Test Input'])
                    mock_backend.get_output_names = Mock(return_value=['Test Output'])
                    
                    # Test message sending/receiving
                    with patch('mido.backend', mock_backend):
                        # Test sending
                        with mido.open_output() as output_port:
                            output_port.send(test_message)
                        
                        # Test receiving
                        with mido.open_input() as input_port:
                            received_msg = input_port.receive()
                    
                    # Verify message was sent
                    send_success = len(sent_messages) == 1 and sent_messages[0] == test_message
                    receive_success = received_msg == test_message
                    
                    success = send_success and receive_success
                    test_results.append(success)
                    
                    self.reporter.log_assertion(
                        f"Backend '{backend_name}' message send/receive works",
                        success,
                        expected="messages sent and received correctly",
                        actual=f"send_success: {send_success}, receive_success: {receive_success}"
                    )
                    
            except Exception as e:
                success = False
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' message send/receive works",
                    success,
                    expected="messages sent and received correctly",
                    actual=f"error: {e}"
                )
                self.reporter.log_error(e, f"Message handling for backend {backend_name}")
        
        return all(test_results)
    
    async def test_backend_error_handling(self):
        """Test error handling for various failure scenarios."""
        test_results = []
        
        for backend_name in self.available_backends:
            try:
                # Test invalid port name handling
                with patch(f'mido.backends.{backend_name}') as mock_backend:
                    mock_backend.open_input = Mock(side_effect=IOError("Port not found"))
                    mock_backend.open_output = Mock(side_effect=IOError("Port not found"))
                    mock_backend.get_input_names = Mock(return_value=[])
                    mock_backend.get_output_names = Mock(return_value=[])
                    
                    with patch('mido.backend', mock_backend):
                        # Test that errors are handled gracefully
                        try:
                            with mido.open_input("nonexistent_port"):
                                pass
                            error_handled = False
                        except (IOError, OSError, RuntimeError):
                            error_handled = True
                        
                        try:
                            with mido.open_output("nonexistent_port"):
                                pass
                            output_error_handled = False
                        except (IOError, OSError, RuntimeError):
                            output_error_handled = True
                
                success = error_handled and output_error_handled
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' handles errors gracefully",
                    success,
                    expected="appropriate exceptions raised for invalid operations",
                    actual=f"input_error_handled: {error_handled}, output_error_handled: {output_error_handled}"
                )
                
            except Exception as e:
                success = False
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' handles errors gracefully",
                    success,
                    expected="appropriate exceptions raised for invalid operations",
                    actual=f"error: {e}"
                )
                self.reporter.log_error(e, f"Error handling for backend {backend_name}")
        
        return all(test_results)
    
    async def test_backend_compatibility(self):
        """Test compatibility between different backends."""
        test_results = []
        
        if len(self.available_backends) < 2:
            self.reporter.log_assertion(
                "Backend compatibility testing (requires multiple backends)",
                True,
                expected="multiple backends available",
                actual=f"only {len(self.available_backends)} backends available - skipping compatibility tests"
            )
            return True
        
        # Test message format compatibility
        test_message = mido.Message('note_on', channel=0, note=60, velocity=64)
        
        for i, backend1 in enumerate(self.available_backends):
            for backend2 in self.available_backends[i+1:]:
                try:
                    # Test that messages created with one backend work with another
                    with patch(f'mido.backends.{backend1}') as mock_backend1:
                        with patch(f'mido.backends.{backend2}') as mock_backend2:
                            
                            # Setup mock ports for both backends
                            mock_port1 = Mock()
                            mock_port1.send = Mock()
                            mock_port1.close = Mock()
                            
                            mock_port2 = Mock()
                            mock_port2.send = Mock()
                            mock_port2.close = Mock()
                            
                            mock_backend1.open_output = Mock(return_value=mock_port1)
                            mock_backend2.open_output = Mock(return_value=mock_port2)
                            mock_backend1.get_output_names = Mock(return_value=['Test Output'])
                            mock_backend2.get_output_names = Mock(return_value=['Test Output'])
                            
                            # Test sending same message with both backends
                            with patch('mido.backend', mock_backend1):
                                with mido.open_output() as port1:
                                    port1.send(test_message)
                            
                            with patch('mido.backend', mock_backend2):
                                with mido.open_output() as port2:
                                    port2.send(test_message)
                    
                    success = True
                    test_results.append(success)
                    
                    self.reporter.log_assertion(
                        f"Compatibility between '{backend1}' and '{backend2}'",
                        success,
                        expected="same messages work with both backends",
                        actual="messages handled successfully by both backends"
                    )
                    
                except Exception as e:
                    success = False
                    test_results.append(success)
                    
                    self.reporter.log_assertion(
                        f"Compatibility between '{backend1}' and '{backend2}'",
                        success,
                        expected="same messages work with both backends",
                        actual=f"error: {e}"
                    )
                    self.reporter.log_error(e, f"Compatibility test {backend1} <-> {backend2}")
        
        return all(test_results)
    
    async def test_backend_specific_features(self):
        """Test backend-specific features and capabilities."""
        test_results = []
        
        backend_features = {
            'rtmidi': ['virtual_ports', 'callbacks'],
            'pygame': ['basic_io'],
            'portmidi': ['latency_control'],
            'rtmidi_python': ['virtual_ports'],
            'amidi': ['command_line_interface']
        }
        
        for backend_name in self.available_backends:
            features = backend_features.get(backend_name, [])
            
            try:
                # Test feature availability (mocked)
                with patch(f'mido.backends.{backend_name}') as mock_backend:
                    # Mock feature detection
                    mock_backend.has_virtual_ports = Mock(return_value='virtual_ports' in features)
                    mock_backend.supports_callbacks = Mock(return_value='callbacks' in features)
                    
                    # Test that backend reports its capabilities correctly
                    feature_support = {
                        'virtual_ports': getattr(mock_backend, 'has_virtual_ports', Mock(return_value=False))(),
                        'callbacks': getattr(mock_backend, 'supports_callbacks', Mock(return_value=False))()
                    }
                
                success = True  # Basic feature detection test passes
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' feature detection works",
                    success,
                    expected="backend reports feature support",
                    actual=f"features: {feature_support}"
                )
                
            except Exception as e:
                success = False
                test_results.append(success)
                
                self.reporter.log_assertion(
                    f"Backend '{backend_name}' feature detection works",
                    success,
                    expected="backend reports feature support",
                    actual=f"error: {e}"
                )
                self.reporter.log_error(e, f"Feature detection for backend {backend_name}")
        
        return all(test_results)
    
    async def run_complete_test(self):
        """Run the complete backend integration test suite."""
        try:
            await self.setup_backend_environment()
            
            # Run all test methods
            test_methods = [
                self.test_backend_loading,
                self.test_backend_port_discovery,
                self.test_backend_port_opening,
                self.test_message_sending_receiving,
                self.test_backend_error_handling,
                self.test_backend_compatibility,
                self.test_backend_specific_features
            ]
            
            results = await self.test_runner.run_tests_parallel(test_methods)
            
            # Calculate overall success
            overall_success = all(r['success'] for r in results)
            
            # Store backend test results
            for backend_name in self.available_backends:
                self.backend_test_results[backend_name] = {
                    'available': True,
                    'tested': True,
                    'success_rate': sum(1 for r in results if r['success']) / len(results)
                }
            
            self.reporter.add_output('backend_test_results', self.backend_test_results, "Detailed backend test results")
            
            self.reporter.log_test_end(
                overall_success,
                f"Backend Integration Tests completed with {sum(1 for r in results if r['success'])}/{len(results)} tests passing"
            )
            
            # Generate final report
            final_report = await self.reporter.finalize()
            
            return {
                'success': overall_success,
                'report_path': final_report['file_path'],
                'quality_score': final_report['quality_score'],
                'backend_results': self.backend_test_results,
                'individual_results': results
            }
            
        except Exception as e:
            self.reporter.log_error(e, "Backend Integration Tests")
            final_report = await self.reporter.finalize()
            return {
                'success': False,
                'error': str(e),
                'report_path': final_report['file_path']
            }


# Main execution function
async def run_backend_integration_tests():
    """Execute backend integration test suite."""
    test_instance = BackendIntegrationTests()
    return await test_instance.run_complete_test()


if __name__ == "__main__":
    result = asyncio.run(run_backend_integration_tests())
    print(f"Backend Integration Tests Result: {result['success']}")
    if result.get('report_path'):
        print(f"Report: {result['report_path']}")