from typing import Any, Dict, List


class MessageFilter:
    DROP_CONTENT_TYPES = frozenset({"video", "audio"})
    KEEP_CONTENT_TYPES = frozenset({"text", "image_url"})
    DROP_TOP_FIELDS = ("tools", "function_call", "tool_choice")

    @staticmethod
    def clean_content(content: Any) -> List[Dict[str, Any]]:
        if content is None:
            return []
        cleaned: List[Dict[str, Any]] = []
        if isinstance(content, str):
            cleaned.append({"type": "text", "text": content})
            return cleaned
        if isinstance(content, list):
            for block in content:
                if not isinstance(block, dict):
                    continue
                block_type = block.get("type", "")
                if block_type in MessageFilter.DROP_CONTENT_TYPES:
                    continue
                if block_type in MessageFilter.KEEP_CONTENT_TYPES:
                    cleaned.append(block)
            return cleaned
        return cleaned

    @staticmethod
    def clean_message(msg: Dict[str, Any]) -> Dict[str, Any]:
        role = msg.get("role", "user")
        cleaned = {
            "role": role,
            "content": MessageFilter.clean_content(msg.get("content")),
        }
        for field in ("tool_calls", "function_call"):
            cleaned.pop(field, None)
        return cleaned

    @staticmethod
    def clean_request(payload: Dict[str, Any]) -> Dict[str, Any]:
        payload = dict(payload)
        for field in MessageFilter.DROP_TOP_FIELDS:
            payload.pop(field, None)
        return payload

    @staticmethod
    def process_messages(messages: List[Any]) -> List[Dict[str, Any]]:
        raw_messages: List[Dict[str, Any]] = []
        for msg in messages:
            if not isinstance(msg, dict):
                continue
            cleaned = MessageFilter.clean_message(msg)
            if cleaned["content"] or cleaned["role"] in ("assistant", "system"):
                raw_messages.append(cleaned)
        return raw_messages
