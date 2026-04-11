from __future__ import annotations

from fastapi import APIRouter, Depends

from app.agents.llm_client import LLMClient
from app.deps import get_current_user
from app.models import User
from app.runtime_settings import get_runtime_settings, mask_secret, update_runtime_settings
from app.schemas import (
    IntegrationSettingsRead,
    IntegrationSettingsUpdate,
    IntegrationTestResponse,
)

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/integrations", response_model=IntegrationSettingsRead)
def get_integrations(_: User = Depends(get_current_user)) -> IntegrationSettingsRead:
    settings = get_runtime_settings()
    return _serialize_settings(settings)


@router.put("/integrations", response_model=IntegrationSettingsRead)
def update_integrations(
    payload: IntegrationSettingsUpdate,
    _: User = Depends(get_current_user),
) -> IntegrationSettingsRead:
    settings = update_runtime_settings(payload.model_dump())
    return _serialize_settings(settings)


@router.post("/integrations/test", response_model=IntegrationTestResponse)
async def test_integrations(_: User = Depends(get_current_user)) -> IntegrationTestResponse:
    settings = get_runtime_settings()
    llm_client = LLMClient()

    dashscope_connected, dashscope_message = await llm_client.ping("qwen")
    openai_connected, openai_message = await llm_client.ping("openai")

    if settings.active_model_provider == "openai":
        active_connected, active_message = openai_connected, openai_message
    else:
        active_connected, active_message = dashscope_connected, dashscope_message

    return IntegrationTestResponse(
        active_model_provider=settings.active_model_provider,
        active_model_connected=active_connected,
        active_model_message=active_message,
        dashscope_connected=dashscope_connected,
        dashscope_message=dashscope_message,
        openai_connected=openai_connected,
        openai_message=openai_message,
        amap_configured=bool(settings.amap_web_key),
        live_data_enabled=bool(settings.amap_web_key),
    )


def _serialize_settings(settings) -> IntegrationSettingsRead:
    active_label = "OpenAI" if settings.active_model_provider == "openai" else "Qwen"
    return IntegrationSettingsRead(
        active_model_provider=settings.active_model_provider,
        active_model_label=active_label,
        dashscope_api_key_masked=mask_secret(settings.dashscope_api_key),
        dashscope_configured=bool(settings.dashscope_api_key),
        dashscope_base_url=settings.dashscope_base_url,
        dashscope_model=settings.dashscope_model,
        openai_api_key_masked=mask_secret(settings.openai_api_key),
        openai_configured=bool(settings.openai_api_key),
        openai_base_url=settings.openai_base_url,
        openai_model=settings.openai_model,
        amap_web_key_masked=mask_secret(settings.amap_web_key),
        amap_configured=bool(settings.amap_web_key),
        live_data_enabled=bool(settings.amap_web_key),
        updated_at=settings.updated_at,
    )
