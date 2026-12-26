import threading
from typing import Any, Dict, List, Optional
from . import utils
from .models import Session


class SessionManager:
    def __init__(self) -> None:
        self._sessions: Dict[str, Session] = {}
        self._lock = threading.Lock()
        self._auto_reply = True
        self._today = utils.today_str()
        self._today_count = 0
        self._start_time = utils.current_timestamp()

    def set_auto_reply(self, enabled: bool) -> bool:
        with self._lock:
            self._auto_reply = bool(enabled)
            return self._auto_reply

    def is_auto_reply(self) -> bool:
        with self._lock:
            return self._auto_reply

    def _rollover_if_needed(self) -> None:
        today = utils.today_str()
        if today != self._today:
            self._today = today
            self._today_count = 0

    def bump_request(self) -> None:
        with self._lock:
            self._rollover_if_needed()
            self._today_count += 1

    def today_count(self) -> int:
        with self._lock:
            self._rollover_if_needed()
            return self._today_count

    def uptime_seconds(self) -> float:
        return utils.current_timestamp() - self._start_time

    def create(self, raw_messages: List[Dict[str, Any]], has_image: bool) -> Session:
        session = Session(
            sid=utils.build_sid(),
            time=utils.now_str(),
            raw_messages=raw_messages,
            history=list(raw_messages),
            has_image=has_image,
            event=threading.Event(),
        )
        with self._lock:
            self._sessions[session.sid] = session
        return session

    def get(self, sid: str) -> Optional[Session]:
        return self._sessions.get(sid)

    def all_waiting(self) -> List[Session]:
        with self._lock:
            waiting = [s for s in self._sessions.values() if s.status == "waiting"]
            waiting.sort(key=lambda s: s.time, reverse=True)
            return waiting

    def all_completed(self) -> List[Session]:
        with self._lock:
            completed = [s for s in self._sessions.values() if s.status == "completed"]
            completed.sort(key=lambda s: s.time, reverse=True)
            return completed

    def waiting_count(self) -> int:
        return sum(1 for s in self._sessions.values() if s.status == "waiting")

    def completed_count(self) -> int:
        return sum(1 for s in self._sessions.values() if s.status == "completed")

    def submit_reply(self, sid: str, reply_content: str) -> bool:
        session = self.get(sid)
        if session is None:
            return False
        with self._lock:
            if session.replied:
                return False
            session.reply = reply_content
            session.replied = True
            session.status = "completed"
            session.history.append(
                {"role": "assistant", "content": [{"type": "text", "text": reply_content}]}
            )
            session.event.set()
        return True

    def close_session(self, sid: str) -> bool:
        with self._lock:
            if sid not in self._sessions:
                return False
            self._sessions.pop(sid, None)
        return True


session_manager = SessionManager()
