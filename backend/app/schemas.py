from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class TripPlanningRequest(BaseModel):
    destination: str = Field(min_length=1, max_length=120)
    start_date: date
    end_date: date
    travelers: int = Field(default=2, ge=1, le=12)
    budget_level: Literal["economy", "balanced", "premium"] = "balanced"
    budget_amount_per_person: float | None = Field(default=None, ge=0)
    interests: list[str] = Field(default_factory=list)
    interests_text: str = Field(default="", max_length=300)
    preferred_transport: Literal["walking", "public", "taxi", "mixed"] = "mixed"
    food_preferences: list[str] = Field(default_factory=list)
    food_preferences_text: str = Field(default="", max_length=300)
    hotel_style: str = Field(default="design hotel", max_length=80)
    pace: Literal["relaxed", "balanced", "intensive"] = "balanced"
    notes: str = Field(default="", max_length=600)
    user_prompt: str = Field(default="", max_length=1600)

    @model_validator(mode="after")
    def validate_date_range(self) -> "TripPlanningRequest":
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be earlier than start date.")
        if (self.end_date - self.start_date).days > 14:
            raise ValueError("Trip planning currently supports up to 15 days.")
        return self


class TripSaveRequest(BaseModel):
    title: str | None = Field(default=None, max_length=255)
    plan: dict[str, Any]


class TripRead(BaseModel):
    id: int
    title: str
    destination: str
    start_date: date
    end_date: date
    created_at: datetime
    updated_at: datetime
    plan: dict[str, Any]


class TripListItem(BaseModel):
    id: int
    title: str
    destination: str
    start_date: date
    end_date: date
    created_at: datetime
    updated_at: datetime
    budget_total: float = 0
    planner_mode: str = "demo"


class MessageResponse(BaseModel):
    message: str


class IntegrationSettingsRead(BaseModel):
    active_model_provider: Literal["qwen", "openai"] = "qwen"
    active_model_label: str = "Qwen"

    dashscope_api_key_masked: str = ""
    dashscope_configured: bool = False
    dashscope_base_url: str
    dashscope_model: str

    openai_api_key_masked: str = ""
    openai_configured: bool = False
    openai_base_url: str
    openai_model: str

    amap_web_key_masked: str = ""
    amap_configured: bool = False
    live_data_enabled: bool = False
    updated_at: str | None = None


class IntegrationSettingsUpdate(BaseModel):
    active_model_provider: Literal["qwen", "openai"] | None = None

    dashscope_api_key: str | None = Field(default=None, max_length=256)
    dashscope_base_url: str | None = Field(default=None, max_length=255)
    dashscope_model: str | None = Field(default=None, max_length=120)

    openai_api_key: str | None = Field(default=None, max_length=256)
    openai_base_url: str | None = Field(default=None, max_length=255)
    openai_model: str | None = Field(default=None, max_length=120)

    amap_web_key: str | None = Field(default=None, max_length=128)


class IntegrationTestResponse(BaseModel):
    active_model_provider: Literal["qwen", "openai"] = "qwen"
    active_model_connected: bool
    active_model_message: str

    dashscope_connected: bool
    dashscope_message: str

    openai_connected: bool
    openai_message: str

    amap_configured: bool
    live_data_enabled: bool
