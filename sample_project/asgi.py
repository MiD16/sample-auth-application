"""
ASGI config for my project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/howto/deployment/asgi/
"""

import asyncio.selector_events

# Monkey-patch to handle the free-threaded race condition
original_close_self_pipe = (
    asyncio.selector_events.BaseSelectorEventLoop._close_self_pipe
)


def patched_close_self_pipe(self):
    try:
        original_close_self_pipe(self)
    except (ValueError, OSError):
        # In 3.14t, the FD is often already -1 or closed.
        # We ignore it here because the loop is being destroyed anyway.
        pass


asyncio.selector_events.BaseSelectorEventLoop._close_self_pipe = patched_close_self_pipe

import asyncio
import os

import django
from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sample_project.settings")
# Initialize Django ASGI application early to ensure the AppRegistry
# is populated before importing code that may import ORM models.
django.setup()

django_asgi_app = get_asgi_application()


async def application(scope, receive, send):
    try:
        if scope["type"] in {"http", "lifespan"}:
            await django_asgi_app(scope, receive, send)
        else:
            raise NotImplementedError(f"Unknown scope type: {scope['type']}")
    finally:
        # 2026 Free-threaded fix:
        # Prevent the loop from being left in a 'closing' state
        # that triggers the deallocator error.
        loop = asyncio.get_event_loop()
        if loop.is_closed() and hasattr(loop, "_selector"):
            # Manually nullify the selector to stop __del__ from crashing
            loop._selector = None
