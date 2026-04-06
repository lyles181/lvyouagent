from __future__ import annotations

from fastapi import APIRouter, Depends

from app.agents.qwen_client import QwenClient
from app.deps import get_current_user
from app.models import User
from app.runtime_settings import get_runtime_settings, mask_secret, update_runtime_settings
from app.schemas import (
    IntegrationSettingsRead,
    IntegrationTestResponse,
    IntegrationSettingsUpdate,
)

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/integrations", response_model=IntegrationSettingsRead)
def get_integrations(_: User = Depends(get_current_user)) -> IntegrationSettingsRead:
    settings = get_runtime_settings()
    return IntegrationSettingsRead(
        dashscope_api_key_masked=mask_secret(settings.dashscope_api_key),
        dashscope_configured=bool(settings.dashscope_api_key),
        dashscope_base_url=settings.dashscope_base_url,
        dashscope_model=settings.dashscope_model,
        amap_web_key_masked=mask_secret(settings.amap_web_key),
        amap_configured=bool(settings.amap_web_key),
        live_data_enabled=bool(settings.amap_web_key),
        updated_at=settings.updated_at,
    )


@router.put("/integrations", response_model=IntegrationSettingsRead)
def update_integrations(
    payload: IntegrationSettingsUpdate,
    _: User = Depends(get_current_user),
) -> IntegrationSettingsRead:
    settings = update_runtime_settings(payload.model_dump())
    return IntegrationSettingsRead(
        dashscope_api_key_masked=mask_secret(settings.dashscope_api_key),
        dashscope_configured=bool(settings.dashscope_api_key),
        dashscope_base_url=settings.dashscope_base_url,
        dashscope_model=settings.dashscope_model,
        amap_web_key_masked=mask_secret(settings.amap_web_key),
        amap_configured=bool(settings.amap_web_key),
        live_data_enabled=bool(settings.amap_web_key),
        updated_at=settings.updated_at,
    )


@router.post("/integrations/test", response_model=IntegrationTestResponse)
async def test_integrations(_: User = Depends(get_current_user)) -> IntegrationTestResponse:
    settings = get_runtime_settings()
    qwen_client = QwenClient()
    connected, message = await qwen_client.ping()
    return IntegrationTestResponse(
        dashscope_connected=connected,
        dashscope_message=message,
        amap_configured=bool(settings.amap_web_key),
        live_data_enabled=bool(settings.amap_web_key),
    )
