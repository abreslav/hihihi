import pytest
from django.test import TestCase, Client
from django.urls import reverse


class TestHomeEndpoint(TestCase):
    """Endpoint tests for home view."""

    def setUp(self):
        """Set up test fixtures."""
        self.client = Client()

    @pytest.mark.timeout(30)
    def test_home_view_get_request(self):
        """
        Endpoint test for home view - GET request
        Original method FQN: django_app.views.home
        """
        # Make GET request to home endpoint
        response = self.client.get(reverse('home'))

        # Assert response status code
        self.assertEqual(response.status_code, 200)

        # Assert response contains expected content
        self.assertContains(response, 'Hello from CodeSpeak!')
        self.assertContains(response, 'Welcome to your Django application')
        self.assertContains(response, 'Powered by Django & Tailwind CSS')

        # Assert correct template is used
        self.assertTemplateUsed(response, 'django_app/home.html')

        # Assert correct content type
        self.assertEqual(response['Content-Type'], 'text/html; charset=utf-8')

    @pytest.mark.timeout(30)
    def test_home_view_post_request(self):
        """
        Endpoint test for home view - POST request (should work with same template)
        Original method FQN: django_app.views.home
        """
        # Make POST request to home endpoint
        response = self.client.post(reverse('home'))

        # Assert response status code (Django render() works with any HTTP method)
        self.assertEqual(response.status_code, 200)

        # Assert response contains expected content
        self.assertContains(response, 'Hello from CodeSpeak!')
        self.assertContains(response, 'Welcome to your Django application')

        # Assert correct template is used
        self.assertTemplateUsed(response, 'django_app/home.html')

    @pytest.mark.timeout(30)
    def test_home_view_different_http_methods(self):
        """
        Endpoint test for home view - different HTTP methods
        Original method FQN: django_app.views.home
        """
        # Test various HTTP methods (Django render() should handle them all)
        methods_to_test = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'HEAD', 'OPTIONS']

        for method in methods_to_test:
            with self.subTest(method=method):
                response = getattr(self.client, method.lower())(reverse('home'))

                # All methods should return 200 since the view doesn't restrict methods
                self.assertEqual(response.status_code, 200)

                # For HEAD and OPTIONS, content might be different
                if method not in ['HEAD', 'OPTIONS']:
                    self.assertContains(response, 'Hello from CodeSpeak!')

    @pytest.mark.timeout(30)
    def test_home_view_url_resolution(self):
        """
        Endpoint test for home view - URL resolution
        Original method FQN: django_app.views.home
        """
        # Test that the root URL resolves to home view
        response = self.client.get('/')

        # Assert response status code
        self.assertEqual(response.status_code, 200)

        # Assert response contains expected content
        self.assertContains(response, 'Hello from CodeSpeak!')

        # Assert correct template is used
        self.assertTemplateUsed(response, 'django_app/home.html')

    @pytest.mark.timeout(30)
    def test_home_view_context_data(self):
        """
        Endpoint test for home view - verify context data
        Original method FQN: django_app.views.home
        """
        # Make request to home endpoint
        response = self.client.get(reverse('home'))

        # Assert response status code
        self.assertEqual(response.status_code, 200)

        # The home view doesn't pass explicit context, so context should be minimal
        # Just verify we can access the context (should not raise exception)
        context = response.context
        self.assertIsNotNone(context)

        # Verify the view function doesn't add any custom context
        # (since it's a simple render call without additional context)
        # We mainly verify that the template renders successfully
        self.assertContains(response, 'HelloWorld - CodeSpeak')  # Title from template