import json
import time
import logging
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger('django_app')


class RequestResponseLoggingMiddleware(MiddlewareMixin):
    """Middleware to log all HTTP requests and responses in JSON format."""

    def process_request(self, request):
        """Process the request and store start time."""
        request._start_time = time.time()
        return None

    def process_response(self, request, response):
        """Log the request-response pair."""
        try:
            # Calculate processing duration
            duration = time.time() - getattr(request, '_start_time', time.time())

            # Get request body size
            request_body_size = len(getattr(request, 'body', b''))

            # Get response body size
            response_body_size = len(getattr(response, 'content', b''))

            # Prepare request headers (convert to dict)
            request_headers = dict(request.headers)

            # Prepare response headers
            response_headers = dict(response.items()) if hasattr(response, 'items') else {}

            # Determine if we should log full response body (for error responses)
            log_response_body = response.status_code >= 400
            response_body_content = ""
            if log_response_body and hasattr(response, 'content'):
                try:
                    response_body_content = response.content.decode('utf-8', errors='ignore')
                except:
                    response_body_content = "<unable to decode response body>"

            # Create log entry
            log_entry = {
                "event": "http_request_response",
                "request": {
                    "method": request.method,
                    "url": request.get_full_path(),
                    "headers": request_headers,
                    "body_size": request_body_size
                },
                "response": {
                    "status": response.status_code,
                    "headers": response_headers,
                    "body_size": response_body_size,
                    "processing_duration_seconds": round(duration, 4)
                }
            }

            # Add response body for error responses
            if log_response_body and response_body_content:
                log_entry["response"]["body"] = response_body_content

            # Log the entry
            logger.info(json.dumps(log_entry))

        except Exception as e:
            # Log any errors in the logging middleware itself
            logger.error(json.dumps({
                "event": "middleware_error",
                "error": str(e),
                "message": "Error in RequestResponseLoggingMiddleware"
            }))

        return response