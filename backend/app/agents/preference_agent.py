from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent
from app.schemas import TripPlanningRequest


class PreferenceAgent(BaseAgent):
    async def analyze(
        self,
        payload: TripPlanningRequest,
        live_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if self.llm_client.available:
            try:
                return await self._generate_with_llm(payload, live_context or {})
            except Exception:
                if not self.settings.allow_demo_mode:
                    raise

        return self._fallback_profile(payload)

    async def _generate_with_llm(
        self,
        payload: TripPlanningRequest,
        live_context: dict[str, Any],
    ) -> dict[str, Any]:
        system_prompt = (
            "You are a travel preference analyst. "
            "Read the user's original wording carefully and infer real interests, budget strategy, pace, and must-have experiences. "
            "Return valid JSON only."
        )
        user_prompt = f"""
Analyze this trip request and return JSON with the following shape:
{{
  "persona_title": "one-line travel persona",
  "travel_focus": "concise summary of the user's main travel goal",
  "experience_goals": ["goal 1", "goal 2", "goal 3"],
  "cost_strategy": "how to allocate budget",
  "must_have_tags": ["tag 1", "tag 2", "tag 3"],
  "vibe_keywords": ["keyword 1", "keyword 2", "keyword 3"]
}}

Structured inputs:
- destination: {payload.destination}
- dates: {payload.start_date} to {payload.end_date}
- travelers: {payload.travelers}
- budget_level: {payload.budget_level}
- budget_amount_per_person: {payload.budget_amount_per_person if payload.budget_amount_per_person is not None else "not provided"}
- preferred_transport: {payload.preferred_transport}
- hotel_style: {payload.hotel_style}
- pace: {payload.pace}

Original text inputs:
- interests_text: {payload.interests_text or ", ".join(payload.interests) or "not provided"}
- food_preferences_text: {payload.food_preferences_text or ", ".join(payload.food_preferences) or "not provided"}
- notes: {payload.notes or "not provided"}
- full_user_prompt: {payload.user_prompt or "not provided"}

Live context:
{live_context}
"""
        return await self.llm_client.complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.3,
        )

    def _fallback_profile(self, payload: TripPlanningRequest) -> dict[str, Any]:
        interest_text = (
            payload.interests_text
            or ", ".join(payload.interests[:3])
            or "city landmarks and local experiences"
        )
        pace_map = {
            "relaxed": "relaxed",
            "balanced": "balanced",
            "intensive": "high-energy",
        }
        budget_map = {
            "economy": "Keep the budget focused on high-value sights and practical dining choices.",
            "balanced": "Balance classic attractions, local food, and comfortable stays.",
            "premium": "Prioritize quality stays, standout meals, and richer experiences.",
        }
        extra_budget_note = (
            f" Target budget per traveler is around {payload.budget_amount_per_person:.0f}."
            if payload.budget_amount_per_person is not None
            else ""
        )
        return {
            "persona_title": f"{pace_map.get(payload.pace, 'balanced')} {payload.destination} explorer",
            "travel_focus": (
                f"This trip centers on {interest_text}, while keeping routing practical and the budget readable."
                f"{extra_budget_note}"
            ),
            "experience_goals": [
                "Make each day feel intentional rather than overfilled.",
                "Keep attractions, meals, and hotel choices aligned to the same areas.",
                "Retain local signature experiences without losing budget visibility.",
            ],
            "cost_strategy": budget_map.get(payload.budget_level, budget_map["balanced"]),
            "must_have_tags": payload.interests[:4] or ["landmark", "food", "walkable"],
            "vibe_keywords": [payload.destination, payload.pace, payload.budget_level],
        }
