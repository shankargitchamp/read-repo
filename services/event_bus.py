# services/event_bus.py
"""
Light event bus for external listeners (logs, monitoring). This is separate from A2A broker.
"""

from services.observability import get_logger

logger = get_logger("event_bus")

class EventBus:
    def __init__(self):
        self.listeners = []

    def publish(self, topic: str, payload: dict):
        for l in self.listeners:
            try:
                l(topic, payload)
            except Exception:
                logger.exception("listener error")

    def subscribe(self, callback):
        self.listeners.append(callback)
