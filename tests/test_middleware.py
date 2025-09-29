import pytest
import time
import json
from unittest.mock import Mock, patch, MagicMock
from django.test import TestCase, RequestFactory
from django.http import HttpResponse

from django_app.middleware import RequestResponseLoggingMiddleware


class TestRequestResponseLoggingMiddleware(TestCase):
    """Unit tests for RequestResponseLoggingMiddleware."""

    def setUp(self):
        """Set up test fixtures."""
        self.middleware = RequestResponseLoggingMiddleware(Mock())
        self.factory = RequestFactory()

    @pytest.mark.timeout(30)
    def test_process_request_sets_start_time(self):
        """
        Unit test for RequestResponseLoggingMiddleware.process_request
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_request
        """
        # Create a mock request
        request = self.factory.get('/')

        # Process the request
        result = self.middleware.process_request(request)

        # Assert that start time was set
        self.assertTrue(hasattr(request, '_start_time'))
        self.assertIsInstance(request._start_time, float)
        self.assertIsNone(result)  # process_request should return None

    @pytest.mark.timeout(30)
    def test_process_request_start_time_is_current_time(self):
        """
        Unit test for RequestResponseLoggingMiddleware.process_request - verify start time is approximately current
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_request
        """
        # Record time before processing
        before_time = time.time()

        # Create a mock request
        request = self.factory.get('/')

        # Process the request
        self.middleware.process_request(request)

        # Record time after processing
        after_time = time.time()

        # Assert start time is between before and after times
        self.assertGreaterEqual(request._start_time, before_time)
        self.assertLessEqual(request._start_time, after_time)

    @pytest.mark.timeout(30)
    @patch('django_app.middleware.logger')
    def test_process_response_basic_logging(self, mock_logger):
        """
        Unit test for RequestResponseLoggingMiddleware.process_response - basic logging functionality
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_response
        """
        # Create request with start time and body content
        request = self.factory.post('/test-path?param=value', data=b'test body content', content_type='application/octet-stream')
        request._start_time = time.time() - 0.5  # 500ms ago

        # Create response
        response = HttpResponse(b'test response content', status=200)
        response['Content-Type'] = 'text/html'

        # Process response
        result = self.middleware.process_response(request, response)

        # Assert the response is returned unchanged
        self.assertEqual(result, response)

        # Assert logger.info was called
        mock_logger.info.assert_called_once()

        # Parse the logged JSON
        logged_data = json.loads(mock_logger.info.call_args[0][0])

        # Verify log structure
        self.assertEqual(logged_data['event'], 'http_request_response')
        self.assertEqual(logged_data['request']['method'], 'POST')
        self.assertEqual(logged_data['request']['url'], '/test-path?param=value')
        self.assertGreater(logged_data['request']['body_size'], 0)  # Should have some body content
        self.assertEqual(logged_data['response']['status'], 200)
        self.assertEqual(logged_data['response']['body_size'], len(b'test response content'))
        self.assertIn('processing_duration_seconds', logged_data['response'])
        self.assertIsInstance(logged_data['response']['processing_duration_seconds'], float)

    @pytest.mark.timeout(30)
    @patch('django_app.middleware.logger')
    def test_process_response_error_response_logs_body(self, mock_logger):
        """
        Unit test for RequestResponseLoggingMiddleware.process_response - error responses include body
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_response
        """
        # Create request with start time (GET request has empty body)
        request = self.factory.get('/error-path')
        request._start_time = time.time() - 0.1  # 100ms ago

        # Create error response
        error_content = b'{"error": "Not found"}'
        response = HttpResponse(error_content, status=404)

        # Process response
        result = self.middleware.process_response(request, response)

        # Assert the response is returned unchanged
        self.assertEqual(result, response)

        # Parse the logged JSON
        logged_data = json.loads(mock_logger.info.call_args[0][0])

        # Verify error response body is included
        self.assertEqual(logged_data['response']['status'], 404)
        self.assertIn('body', logged_data['response'])
        self.assertEqual(logged_data['response']['body'], '{"error": "Not found"}')

    @pytest.mark.timeout(30)
    @patch('django_app.middleware.logger')
    def test_process_response_success_response_no_body(self, mock_logger):
        """
        Unit test for RequestResponseLoggingMiddleware.process_response - success responses don't include body
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_response
        """
        # Create request with start time
        request = self.factory.get('/success-path')
        request._start_time = time.time() - 0.2  # 200ms ago

        # Create success response
        response = HttpResponse(b'Success content', status=200)

        # Process response
        result = self.middleware.process_response(request, response)

        # Parse the logged JSON
        logged_data = json.loads(mock_logger.info.call_args[0][0])

        # Verify success response body is not included
        self.assertEqual(logged_data['response']['status'], 200)
        self.assertNotIn('body', logged_data['response'])

    @pytest.mark.timeout(30)
    @patch('django_app.middleware.logger')
    def test_process_response_missing_start_time(self, mock_logger):
        """
        Unit test for RequestResponseLoggingMiddleware.process_response - handles missing start time gracefully
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_response
        """
        # Create request without start time
        request = self.factory.get('/test-path')

        # Create response
        response = HttpResponse(b'content', status=200)

        # Process response
        result = self.middleware.process_response(request, response)

        # Assert the response is returned unchanged
        self.assertEqual(result, response)

        # Parse the logged JSON
        logged_data = json.loads(mock_logger.info.call_args[0][0])

        # Verify duration is still calculated (should be very close to 0)
        self.assertIn('processing_duration_seconds', logged_data['response'])
        self.assertGreaterEqual(logged_data['response']['processing_duration_seconds'], 0)
        self.assertLess(logged_data['response']['processing_duration_seconds'], 1)  # Should be very small

    @pytest.mark.timeout(30)
    @patch('django_app.middleware.logger')
    @patch('django_app.middleware.time.time')
    def test_process_response_handles_exceptions(self, mock_time, mock_logger):
        """
        Unit test for RequestResponseLoggingMiddleware.process_response - handles exceptions gracefully
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_response
        """
        # Make time.time() raise an exception to trigger the exception handling
        mock_time.side_effect = Exception("Test exception")

        # Create request with start time
        request = self.factory.get('/test-path')
        request._start_time = 12345.0  # Fixed time

        # Create response
        response = HttpResponse(b'content', status=200)

        # Process response (should not raise exception)
        result = self.middleware.process_response(request, response)

        # Assert the response is returned unchanged
        self.assertEqual(result, response)

        # Verify error was logged
        mock_logger.error.assert_called_once()

        # Parse the error log JSON
        logged_error = json.loads(mock_logger.error.call_args[0][0])

        # Verify error log structure
        self.assertEqual(logged_error['event'], 'middleware_error')
        self.assertEqual(logged_error['error'], 'Test exception')
        self.assertEqual(logged_error['message'], 'Error in RequestResponseLoggingMiddleware')

    @pytest.mark.timeout(30)
    @patch('django_app.middleware.logger')
    def test_process_response_decode_exception(self, mock_logger):
        """
        Unit test for RequestResponseLoggingMiddleware.process_response - handles decode exceptions
        Original method FQN: django_app.middleware.RequestResponseLoggingMiddleware.process_response
        """
        # Create request with start time
        request = self.factory.get('/error-path')
        request._start_time = time.time() - 0.1

        # Create error response with content that will cause decode error
        # Using invalid UTF-8 bytes that will cause a decode error
        response = HttpResponse(status=500)
        # Create a mock response object with problematic content
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.content = Mock()
        mock_response.content.decode.side_effect = Exception("Decode error")
        mock_response.items.return_value = []

        # Mock hasattr to return True for 'content' and 'items'
        def mock_hasattr(obj, attr):
            return attr in ['content', 'items']

        with patch('builtins.hasattr', side_effect=mock_hasattr):
            # Process response
            result = self.middleware.process_response(request, mock_response)

        # Assert the response is returned unchanged
        self.assertEqual(result, mock_response)

        # Parse the logged JSON
        logged_data = json.loads(mock_logger.info.call_args[0][0])

        # Verify that decode exception was handled and fallback message used
        self.assertEqual(logged_data['response']['status'], 500)
        self.assertEqual(logged_data['response']['body'], '<unable to decode response body>')