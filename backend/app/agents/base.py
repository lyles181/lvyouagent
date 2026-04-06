from __future__ import annotations

from app.agents.qwen_client import QwenClient
from app.config import Settings, get_settings


class BaseAgent:
    def __init__(self, qwen_client: QwenClient):
        self.settings: Settings = get_settings()
        self.qwen_client = qwen_client
