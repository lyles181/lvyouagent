from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Literal

from openai import AsyncOpenAI

from app.runtime_settings import get_runtime_settings
from app.utils.json_tools import extract_json_object, extract_text_content

LLMProvider = Literal["qwen", "openai"]


@dataclass(slots=True)
class ProviderConfig:
    provider: LLMProvider
    label: str
    api_key: str
    base_url: str
    model: str


class LLMClient:
    SUPPORTED_PROVIDERS: tuple[LLMProvider, ...] = ("qwen", "openai")

    @property
    def active_provider(self) -> LLMProvider:
        settings = get_runtime_settings()
        if settings.active_model_provider in self.SUPPORTED_PROVIDERS:
            return settings.active_model_provider
        return "qwen"

    @property
    def available(self) -> bool:
        return self.is_provider_available(self.active_provider)

    def is_provider_available(self, provider: str) -> bool:
        settings = get_runtime_settings()
        if provider == "qwen":
            return bool(settings.dashscope_api_key)
        if provider == "openai":
            return bool(settings.openai_api_key)
        return False

    def provider_label(self, provider: str | None = None) -> str:
        resolved = provider or self.active_provider
        return "Qwen" if resolved == "qwen" else "OpenAI"

    def model_name(self, provider: str | None = None) -> str:
        config = self._resolve_provider_config(provider)
        return config.model if config else ""

    async def ping(self, provider: str | None = None) -> tuple[bool, str]:
        client, config = self._build_client(provider)
        label = self.provider_label(provider)
        if not client or not config:
            return False, f"{label} API key is not configured."

        try:
            completion = await client.chat.completions.create(
                model=config.model,
                temperature=0,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a connectivity checker. Reply with a short plain text pong.",
                    },
                    {"role": "user", "content": "ping"},
                ],
            )
        except Exception as error:  # pragma: no cover - network/runtime dependent
            return False, f"{label} connection failed: {error}"

        message = completion.choices[0].message
        content = extract_text_content(message.content).strip() or "pong"
        return True, f"{label} connection succeeded. Model reply: {content[:80]}"

    async def complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        provider: str | None = None,
    ) -> dict[str, Any]:
        completion = await self.chat(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            provider=provider,
        )
        message = completion.choices[0].message
        content = extract_text_content(message.content)
        return extract_json_object(content)

    async def chat(
        self,
        *,
        messages: list[dict[str, Any]],
        temperature: float = 0.7,
        tools: list[dict[str, Any]] | None = None,
        tool_choice: str | dict[str, Any] | None = None,
        provider: str | None = None,
    ) -> Any:
        client, config = self._build_client(provider)
        if not client or not config:
            raise RuntimeError(f"{self.provider_label(provider)} is not configured.")

        payload: dict[str, Any] = {
            "model": config.model,
            "temperature": temperature,
            "messages": messages,
        }
        if tools:
            payload["tools"] = tools
        if tool_choice is not None:
            payload["tool_choice"] = tool_choice

        return await client.chat.completions.create(**payload)

    def normalize_assistant_message(self, message: Any) -> dict[str, Any]:
        normalized: dict[str, Any] = {
            "role": "assistant",
            "content": extract_text_content(message.content) if message.content else "",
        }
        tool_calls = self.extract_tool_calls(message)
        if tool_calls:
            normalized["tool_calls"] = [
                {
                    "id": call["id"],
                    "type": "function",
                    "function": {
                        "name": call["name"],
                        "arguments": call["raw_arguments"],
                    },
                }
                for call in tool_calls
            ]
        return normalized

    def extract_tool_calls(self, message: Any) -> list[dict[str, Any]]:
        normalized: list[dict[str, Any]] = []
        for tool_call in getattr(message, "tool_calls", None) or []:
            raw_arguments = getattr(tool_call.function, "arguments", "") or "{}"
            try:
                arguments = json.loads(raw_arguments)
            except json.JSONDecodeError:
                try:
                    arguments = extract_json_object(raw_arguments)
                except Exception:
                    arguments = {}
            normalized.append(
                {
                    "id": getattr(tool_call, "id", ""),
                    "name": getattr(tool_call.function, "name", ""),
                    "arguments": arguments,
                    "raw_arguments": raw_arguments,
                }
            )
        return normalized

    def build_tool_message(
        self,
        *,
        tool_call_id: str,
        name: str,
        result: Any,
    ) -> dict[str, Any]:
        return {
            "role": "tool",
            "tool_call_id": tool_call_id,
            "name": name,
            "content": json.dumps(result, ensure_ascii=False),
        }

    def _build_client(
        self,
        provider: str | None = None,
    ) -> tuple[AsyncOpenAI | None, ProviderConfig | None]:
        config = self._resolve_provider_config(provider)
        if not config or not config.api_key:
            return None, config

        client = AsyncOpenAI(api_key=config.api_key, base_url=config.base_url)
        return client, config

    def _resolve_provider_config(self, provider: str | None = None) -> ProviderConfig | None:
        settings = get_runtime_settings()
        resolved = provider or settings.active_model_provider or "qwen"

        if resolved == "qwen":
            return ProviderConfig(
                provider="qwen",
                label="Qwen",
                api_key=settings.dashscope_api_key,
                base_url=settings.dashscope_base_url,
                model=settings.dashscope_model,
            )

        if resolved == "openai":
            return ProviderConfig(
                provider="openai",
                label="OpenAI",
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url,
                model=settings.openai_model,
            )

        return None
