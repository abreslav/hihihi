from django.apps import AppConfig
import logging
import atexit


class DjangoAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'django_app'

    def ready(self):
        """Called when the app is ready."""
        logger = logging.getLogger('django_app')
        logger.info('{"event": "server_start", "message": "Server started successfully"}')

        def shutdown_handler():
            logger.info('{"event": "server_shutdown", "message": "Stopping server"}')

        atexit.register(shutdown_handler)
