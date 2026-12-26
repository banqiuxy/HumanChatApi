from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Message:
    role: str = "user"
    content: Any = None
    name: Optional[str] = None


@dataclass
class ChatCompletionRequest:
    model: Optional[str] = None
    messages: List[Any] = field(default_factory=list)
    stream: bool = False
    temperature: Optional[float] = None
    top_p: Optional[float] = None


@dataclass
class ChatCompletionResponse:
    id: str
    object: str = "chat.completion"
    created: int = 0
    model: str = ""
    choices: List[Dict[str, Any]] = field(default_factory=list)
    usage: Dict[str, int] = field(default_factory=lambda: {
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
    })


@dataclass
class ModelInfo:
    id: str
    object: str = "model"
    created: int = 1750000000
    owned_by: str = "humanchatapi"


@dataclass
class Session:
    sid: str
    time: str
    raw_messages: List[Dict[str, Any]]
    has_image: bool
    reply: Optional[str] = None
    status: str = "waiting"
    event: Any = None
    replied: bool = False
    history: List[Dict[str, Any]] = field(default_factory=list)
