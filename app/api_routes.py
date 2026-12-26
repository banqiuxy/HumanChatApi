import json
import threading
from typing import Any, Dict, Tuple
from . import utils
from .message_filter import MessageFilter
from .session_manager import session_manager

MODELS = [
    {
        "id": "humanchat-v1-flash",
        "object": "model",
        "created": 1750000000,
        "owned_by": "humanchatapi",
    }
]
AUTO_REPLY_TEXT = "我暂时不在线，请等待我上线后再使用吧"


def _build_sse(resp_id: str, created: int, model: str, content: str) -> str:
    chunk1 = {
        "id": resp_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [
            {
                "index": 0,
                "delta": {"role": "assistant", "content": content},
                "finish_reason": None,
            }
        ],
    }
    chunk2 = {
        "id": resp_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
    }
    parts = [
        "data: " + json.dumps(chunk1, ensure_ascii=False) + "\n\n",
        "data: " + json.dumps(chunk2, ensure_ascii=False) + "\n\n",
        "data: [DONE]\n\n",
    ]
    return "".join(parts)


def _build_json(resp_id: str, created: int, model: str, content: str) -> str:
    resp = {
        "id": resp_id,
        "object": "chat.completion",
        "created": created,
        "model": model,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
        "usage": {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        },
    }
    return json.dumps(resp, ensure_ascii=False)


def list_models() -> Tuple[int, bytes, str]:
    body = json.dumps({"object": "list", "data": MODELS}, ensure_ascii=False)
    return 200, body.encode("utf-8"), "application/json"


def chat_completions(raw_body: bytes) -> Tuple[int, bytes, str]:
    try:
        payload: Dict[str, Any] = json.loads(raw_body.decode("utf-8"))
    except Exception:
        err = json.dumps({"error": {"message": "Invalid JSON body"}}, ensure_ascii=False)
        return 400, err.encode("utf-8"), "application/json"
    stream = bool(payload.get("stream", False))
    if session_manager.is_auto_reply():
        session_manager.bump_request()
        resp_id = utils.build_response_id()
        created = utils.current_timestamp()
        model = payload.get("model", "humanchat-v1-flash")
        if stream:
            sse = _build_sse(resp_id, created, model, AUTO_REPLY_TEXT)
            return 200, sse.encode("utf-8"), "text/event-stream"
        body = _build_json(resp_id, created, model, AUTO_REPLY_TEXT)
        return 200, body.encode("utf-8"), "application/json"
    payload = MessageFilter.clean_request(payload)
    raw_messages = MessageFilter.process_messages(payload.get("messages", []))
    does_have_image = utils.check_has_image(raw_messages)
    session_manager.bump_request()
    session = session_manager.create(raw_messages, does_have_image)
    session.event.wait()
    resp_id = utils.build_response_id()
    created = utils.current_timestamp()
    model = payload.get("model", "humanchat-v1-flash")
    reply = session.reply or ""
    if stream:
        sse = _build_sse(resp_id, created, model, reply)
        return 200, sse.encode("utf-8"), "text/event-stream"
    body = _build_json(resp_id, created, model, reply)
    return 200, body.encode("utf-8"), "application/json"
