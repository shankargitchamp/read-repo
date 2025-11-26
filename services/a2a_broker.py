# services/a2a_broker.py
import asyncio
from collections import defaultdict
from typing import Callable, Any

class A2ABroker:
    def __init__(self):
        self._subs = defaultdict(list)

    def subscribe(self, topic: str, callback: Callable[[dict], Any]):
        self._subs[topic].append(callback)

    async def publish(self, topic: str, message: dict):
        # schedule callbacks concurrently, but don't await them here
        if topic in self._subs:
            for cb in list(self._subs[topic]):
                try:
                    asyncio.create_task(cb(message))
                except Exception:
                    pass
