from __future__ import annotations

from app.agents.llm_client import LLMClient
from app.config import Settings, get_settings


class BaseAgent:
    def __init__(self, llm_client: LLMClient):
        self.settings: Settings = get_settings()
        self.llm_client = llm_client
