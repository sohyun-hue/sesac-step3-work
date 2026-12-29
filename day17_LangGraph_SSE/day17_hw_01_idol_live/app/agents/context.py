from dataclasses import dataclass, field
from threading import Lock
from typing import Any


@dataclass
class ChatContext:
    user_number: int
    idol_number: int
    idol: dict
    request: str
    now: str
    memories: list[dict]
    schedules: list[dict] | None = None
    photo_url: str | None = None
    photo_number: int | None = None
    photo_error: str | None = None
    photo_lock: Any = field(default_factory=Lock)
