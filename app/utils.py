import datetime
import time
import uuid
from typing import Any, Dict, List


def build_sid(prefix: str = "hc-") -> str:
    return prefix + uuid.uuid4().hex[:16]


def build_response_id(prefix: str = "human-chat-") -> str:
    return prefix + uuid.uuid4().hex[:12]


def now_str() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today_str() -> str:
    return datetime.date.today().strftime("%Y-%m-%d")


def format_duration(seconds: float) -> str:
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}小时{m}分"
    if m:
        return f"{m}分{s}秒"
    return f"{s}秒"


def extract_first_text(raw_messages: List[Dict[str, Any]]) -> str:
    for msg in raw_messages:
        for block in msg.get("content", []):
            if block.get("type") == "text" and block.get("text"):
                text = block["text"].strip()
                if text:
                    return text[:40] + ("..." if len(text) > 40 else "")
    return "[仅图片消息]"


def check_has_image(raw_messages: List[Dict[str, Any]]) -> bool:
    for msg in raw_messages:
        for block in msg.get("content", []):
            if isinstance(block, dict) and block.get("type") == "image_url":
                return True
    return False


def current_timestamp() -> int:
    return int(time.time())
