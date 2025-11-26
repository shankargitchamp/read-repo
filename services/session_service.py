# services/session_service.py
import uuid
from typing import Any, Dict

class SessionService:
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self, metadata: dict = None) -> str:
        sid = str(uuid.uuid4())
        self.sessions[sid] = {'metadata': metadata or {}, 'state': {}}
        return sid

    def get_session(self, sid: str):
        return self.sessions.get(sid)

    def pause_session(self, sid: str):
        s = self.sessions.get(sid)
        if s:
            s['metadata']['paused'] = True

    def resume_session(self, sid: str):
        s = self.sessions.get(sid)
        if s:
            s['metadata']['paused'] = False

