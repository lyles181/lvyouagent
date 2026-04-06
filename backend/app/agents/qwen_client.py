from __future__ import annotations

from typing import Any

from openai import AsyncOpenAI

from app.runtime_settings import get_runtime_settings
from app.utils.json_tools import extract_json_object, extract_text_content


class QwenClient:
    @property
    def available(self) -> bool:
        settings = get_runtime_settings()
        return bool(settings.dashscope_api_key)

    def _build_client(self) -> tuple[AsyncOpenAI | None, Any]:
        settings = get_runtime_settings()
        if not settings.dashscope_api_key:
            return None, settings

        client = AsyncOpenAI(
            api_key=settings.dashscope_api_key,
            base_url=settings.dashscope_base_url,
        )
        return client, settings

    async def ping(self) -> tuple[bool, str]:
        client, settings = self._build_client()
        if not client:
            return False, "未配置 DashScope API Key"

        try:
            completion = await client.chat.completions.create(
                model=settings.dashscope_model,
                temperature=0,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a connectivity checker. Reply with a short plain text pong.",
                    },
                    {"role": "user", "content": "ping"},
                ],
            )
        except Exception as error:
            return False, f"千问连接失败: {error}"

        message = completion.choices[0].message
        content = extract_text_content(message.content).strip() or "pong"
        return True, f"千问连接成功，模型返回: {content[:60]}"

    async def complete_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
    ) -> dict[str, Any]:
        client, settings = self._build_client()
        if not client:
            raise RuntimeError("DashScope API Key 未配置")

        completion = await client.chat.completions.create(
            model=settings.dashscope_model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )

        message = completion.choices[0].message
        content = extract_text_content(message.content)
        return extract_json_object(content)
