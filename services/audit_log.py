# services/audit_log.py
"""
Simple append-only audit log (writes JSON lines to file).
"""

import json
from datetime import datetime

class AuditLog:
    def __init__(self, path="audit.log"):
        self.path = path

    def record(self, event_type: str, payload: dict):
        entry = {"ts": datetime.utcnow().isoformat(), "type": event_type, "payload": payload}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
