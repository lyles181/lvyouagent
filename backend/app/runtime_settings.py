from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel

from app.config import get_settings

RUNTIME_SETTINGS_PATH = Path(__file__).resolve().parents[1] / "runtime_settings.json"
ModelProvider = Literal["qwen", "openai"]


class RuntimeSettings(BaseModel):
    active_model_provider: ModelProvider = "qwen"

    dashscope_api_key: str = ""
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    dashscope_model: str = "qwen-plus"

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"

    amap_web_key: str = ""
    updated_at: str | None = None


def _read_runtime_file() -> dict[str, Any]:
    if not RUNTIME_SETTINGS_PATH.exists():
        return {}

    try:
        return json.loads(RUNTIME_SETTINGS_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def get_runtime_settings() -> RuntimeSettings:
    env_settings = get_settings()
    file_settings = _read_runtime_file()

    return RuntimeSettings(
        active_model_provider=_normalize_provider(
            file_settings.get("active_model_provider") or env_settings.active_model_provider
        ),
        dashscope_api_key=str(
            file_settings.get("dashscope_api_key") or env_settings.dashscope_api_key or ""
        ),
        dashscope_base_url=str(
            file_settings.get("dashscope_base_url")
            or env_settings.dashscope_base_url
            or "https://dashscope.aliyuncs.com/compatible-mode/v1"
        ),
        dashscope_model=str(
            file_settings.get("dashscope_model") or env_settings.dashscope_model or "qwen-plus"
        ),
        openai_api_key=str(file_settings.get("openai_api_key") or env_settings.openai_api_key or ""),
        openai_base_url=str(
            file_settings.get("openai_base_url")
            or env_settings.openai_base_url
            or "https://api.openai.com/v1"
        ),
        openai_model=str(
            file_settings.get("openai_model") or env_settings.openai_model or "gpt-4o-mini"
        ),
        amap_web_key=str(file_settings.get("amap_web_key") or env_settings.amap_web_key or ""),
        updated_at=file_settings.get("updated_at"),
    )


def update_runtime_settings(data: dict[str, Any]) -> RuntimeSettings:
    current = _read_runtime_file()
    current.update({key: value for key, value in data.items() if value is not None})
    if "active_model_provider" in current:
        current["active_model_provider"] = _normalize_provider(current["active_model_provider"])
    current["updated_at"] = datetime.now(timezone.utc).isoformat()
    RUNTIME_SETTINGS_PATH.write_text(
        json.dumps(current, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return get_runtime_settings()


def mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}{'*' * (len(value) - 8)}{value[-4:]}"


def _normalize_provider(value: Any) -> ModelProvider:
    if str(value).lower() == "openai":
        return "openai"
    return "qwen"
