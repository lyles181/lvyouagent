from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from app.config import get_settings

RUNTIME_SETTINGS_PATH = Path(__file__).resolve().parents[1] / "runtime_settings.json"


class RuntimeSettings(BaseModel):
    dashscope_api_key: str = ""
    dashscope_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    dashscope_model: str = "qwen-plus"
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
    merged = RuntimeSettings(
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
        amap_web_key=str(file_settings.get("amap_web_key") or env_settings.amap_web_key or ""),
        updated_at=file_settings.get("updated_at"),
    )
    return merged


def update_runtime_settings(data: dict[str, Any]) -> RuntimeSettings:
    current = _read_runtime_file()
    current.update({key: value for key, value in data.items() if value is not None})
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
