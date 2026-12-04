"""A small local web app that misbehaves on purpose.

Every page in demo_app/static shows one real cause of flaky tests:
late data, a loading overlay, a click handler that arrives late,
an animation, a slow network call, and an unexpected alert.
"""

from demo_app.server import DemoServer, start_server

__all__ = ["DemoServer", "start_server"]
