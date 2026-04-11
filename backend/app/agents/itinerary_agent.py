from __future__ import annotations

import json
from datetime import timedelta
from typing import Any

from app.agents.base import BaseAgent
from app.schemas import TripPlanningRequest
from app.tools.travel_tools import TravelToolKit
from app.utils.json_tools import extract_json_object, extract_text_content

KNOWN_CITIES = ["北京", "上海", "广州", "深圳", "杭州", "成都", "西安", "重庆", "南京", "苏州"]


class ItineraryAgent(BaseAgent):
    def __init__(self, llm_client):
        super().__init__(llm_client)
        self.travel_tools = TravelToolKit()

    async def plan(
        self,
        payload: TripPlanningRequest,
        profile: dict[str, Any],
        live_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if self.llm_client.available:
            try:
                result = await self._generate_with_llm(payload, profile, live_context or {})
                if self._is_destination_aligned(result, payload.destination):
                    result["planner_mode"] = self.llm_client.active_provider
                    return result
            except Exception:
                if not self.settings.allow_demo_mode:
                    raise

        return self._build_demo_plan(payload, profile, live_context or {})

    async def _generate_with_llm(
        self,
        payload: TripPlanningRequest,
        profile: dict[str, Any],
        live_context: dict[str, Any],
    ) -> dict[str, Any]:
        day_count = (payload.end_date - payload.start_date).days + 1
        system_prompt = (
            "You are a senior travel planner building a structured itinerary for a web app. "
            "You may call tools to get live weather, POIs, geocoding, and route information. "
            "Use the tools when they improve accuracy, especially for weather, POI discovery, and route timing. "
            "Never invent another city. Keep every recommendation aligned to the requested destination. "
            "Return valid JSON only in the final answer."
        )
        user_prompt = f"""
Create a complete but editable itinerary JSON for this request.

Final JSON shape:
{{
  "title": "itinerary title",
  "overview": "short overview",
  "travel_tips": ["tip 1", "tip 2", "tip 3"],
  "hotel_recommendations": [
    {{
      "name": "hotel name",
      "address": "hotel address",
      "price_per_night": 600,
      "reason": "why it fits"
    }}
  ],
  "restaurant_recommendations": [
    {{
      "name": "restaurant name",
      "address": "restaurant address",
      "budget": 120,
      "signature": "signature dish",
      "reason": "why it fits"
    }}
  ],
  "days": [
    {{
      "date": "YYYY-MM-DD",
      "theme": "daily theme",
      "summary": "daily summary",
      "items": [
        {{
          "name": "place name",
          "category": "sight|food|hotel|activity",
          "address": "full or useful address",
          "description": "brief description",
          "start_time": "09:00",
          "end_time": "11:00",
          "duration_hours": 2,
          "costs": {{
            "ticket": 0,
            "dining": 0,
            "hotel": 0,
            "transport": 0,
            "other": 0
          }},
          "tags": ["tag 1", "tag 2"],
          "note": "editing note"
        }}
      ]
    }}
  ]
}}

Rules:
- Build exactly {day_count} day objects.
- Each day should usually include 4 to 5 items.
- Cover sights, food, and hotel logically.
- Respect the destination, travel dates, traveler count, budget level, per-person target budget, pace, transport preference, and all original user wording.
- Use live tools when helpful. Prefer at least one weather lookup and one POI search when live tools are available.
- Use geocoding and route tools when checking whether places are realistically grouped.
- Keep costs realistic and readable.

Structured request:
- destination: {payload.destination}
- start_date: {payload.start_date}
- end_date: {payload.end_date}
- travelers: {payload.travelers}
- budget_level: {payload.budget_level}
- budget_amount_per_person: {payload.budget_amount_per_person if payload.budget_amount_per_person is not None else "not provided"}
- preferred_transport: {payload.preferred_transport}
- pace: {payload.pace}
- hotel_style: {payload.hotel_style}
- interests: {payload.interests}
- interests_text: {payload.interests_text or "not provided"}
- food_preferences: {payload.food_preferences}
- food_preferences_text: {payload.food_preferences_text or "not provided"}
- notes: {payload.notes or "not provided"}
- full_user_prompt: {payload.user_prompt or "not provided"}

Preference profile:
{json.dumps(profile, ensure_ascii=False)}

Existing live context:
{json.dumps(live_context, ensure_ascii=False)}
"""

        messages: list[dict[str, Any]] = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        for attempt in range(6):
            completion = await self.llm_client.chat(
                messages=messages,
                temperature=0.45,
                tools=self.travel_tools.definitions,
                tool_choice="auto",
            )
            message = completion.choices[0].message
            messages.append(self.llm_client.normalize_assistant_message(message))

            tool_calls = self.llm_client.extract_tool_calls(message)
            if tool_calls:
                for tool_call in tool_calls:
                    result = await self.travel_tools.call(tool_call["name"], tool_call["arguments"])
                    messages.append(
                        self.llm_client.build_tool_message(
                            tool_call_id=tool_call["id"],
                            name=tool_call["name"],
                            result=result,
                        )
                    )
                continue

            content = extract_text_content(message.content)
            try:
                return extract_json_object(content)
            except Exception:
                if attempt == 5:
                    raise
                messages.append(
                    {
                        "role": "user",
                        "content": "Return the final answer as valid JSON only. Do not include markdown.",
                    }
                )

        raise RuntimeError("Itinerary generation exceeded the tool loop limit.")

    def _build_demo_plan(
        self,
        payload: TripPlanningRequest,
        profile: dict[str, Any],
        live_context: dict[str, Any],
    ) -> dict[str, Any]:
        day_count = (payload.end_date - payload.start_date).days + 1
        attractions = list(live_context.get("attractions") or [])
        foods = list(live_context.get("foods") or [])

        if not attractions:
            attractions = [
                {
                    "name": f"{payload.destination} central landmark",
                    "address": f"{payload.destination} downtown",
                    "type": "attraction",
                },
                {
                    "name": f"{payload.destination} culture museum",
                    "address": f"{payload.destination} museum district",
                    "type": "museum",
                },
                {
                    "name": f"{payload.destination} old town walk",
                    "address": f"{payload.destination} historic area",
                    "type": "historic district",
                },
            ]

        if not foods:
            foods = [
                {
                    "name": f"{payload.destination} local restaurant",
                    "address": f"{payload.destination} central dining area",
                    "type": "restaurant",
                },
                {
                    "name": f"{payload.destination} signature cafe",
                    "address": f"{payload.destination} walkable commercial street",
                    "type": "cafe",
                },
            ]

        hotel_price = {"economy": 420, "balanced": 680, "premium": 1080}[payload.budget_level]
        meal_price = {"economy": 60, "balanced": 110, "premium": 180}[payload.budget_level]
        sight_price = {"economy": 30, "balanced": 60, "premium": 120}[payload.budget_level]

        hotels = [
            {
                "name": f"{payload.destination} smart stay hotel",
                "address": f"{payload.destination} city center",
                "price_per_night": hotel_price,
                "reason": "Chosen for convenient access to major areas and stable overall pacing.",
            },
            {
                "name": f"{payload.destination} design hotel",
                "address": f"{payload.destination} core urban district",
                "price_per_night": int(hotel_price * 1.15),
                "reason": "Fits users who want a more polished stay while keeping the route practical.",
            },
        ]

        restaurants = [
            {
                "name": foods[0]["name"],
                "address": foods[0]["address"],
                "budget": meal_price,
                "signature": "local signature dish",
                "reason": "Works as a dependable local meal stop within the daily route.",
            },
            {
                "name": foods[min(1, len(foods) - 1)]["name"],
                "address": foods[min(1, len(foods) - 1)]["address"],
                "budget": int(meal_price * 0.8),
                "signature": "casual local snack or cafe",
                "reason": "Adds a lighter local food stop without overloading the day.",
            },
        ]

        days: list[dict[str, Any]] = []
        for day_index in range(day_count):
            current_date = payload.start_date + timedelta(days=day_index)
            spot_a = attractions[(day_index * 2) % len(attractions)]
            spot_b = attractions[(day_index * 2 + 1) % len(attractions)]
            dinner = restaurants[day_index % len(restaurants)]
            hotel = hotels[day_index % len(hotels)]

            items = [
                {
                    "name": spot_a["name"],
                    "category": "sight",
                    "address": spot_a["address"],
                    "description": f"Start the day with a representative stop in {payload.destination}.",
                    "start_time": "09:00",
                    "end_time": "11:00",
                    "duration_hours": 2,
                    "costs": {
                        "ticket": sight_price,
                        "dining": 0,
                        "hotel": 0,
                        "transport": 18,
                        "other": 0,
                    },
                    "tags": ["landmark", "daylight"],
                    "note": "Good first stop for an editable daily route.",
                },
                {
                    "name": spot_b["name"],
                    "category": "activity",
                    "address": spot_b["address"],
                    "description": "Continue with a second stop that keeps the theme and area coherent.",
                    "start_time": "14:00",
                    "end_time": "16:30",
                    "duration_hours": 2.5,
                    "costs": {
                        "ticket": int(sight_price * 0.8),
                        "dining": 0,
                        "hotel": 0,
                        "transport": 20,
                        "other": 0,
                    },
                    "tags": ["culture", "walkable"],
                    "note": "Can be swapped out if the user wants a different focus.",
                },
                {
                    "name": dinner["name"],
                    "category": "food",
                    "address": dinner["address"],
                    "description": f"Recommended meal: {dinner['signature']}",
                    "start_time": "18:30",
                    "end_time": "20:00",
                    "duration_hours": 1.5,
                    "costs": {
                        "ticket": 0,
                        "dining": dinner["budget"] * payload.travelers,
                        "hotel": 0,
                        "transport": 15,
                        "other": 0,
                    },
                    "tags": ["food", "local"],
                    "note": dinner["reason"],
                },
                {
                    "name": hotel["name"],
                    "category": "hotel",
                    "address": hotel["address"],
                    "description": "Base for ending the day and starting the next route smoothly.",
                    "start_time": "20:30",
                    "end_time": "21:00",
                    "duration_hours": 0.5,
                    "costs": {
                        "ticket": 0,
                        "dining": 0,
                        "hotel": hotel["price_per_night"],
                        "transport": 0,
                        "other": 0,
                    },
                    "tags": ["hotel", payload.hotel_style or "comfortable"],
                    "note": hotel["reason"],
                },
            ]

            days.append(
                {
                    "date": current_date.isoformat(),
                    "theme": f"Day {day_index + 1}: {payload.destination} highlight route",
                    "summary": (
                        f"Focused on {payload.destination} signature experiences with a practical route, "
                        f"clear meal stop, and comfortable nightly base."
                    ),
                    "items": items,
                }
            )

        tips = [
            "Weather can change quickly, so indoor stops are useful backup options.",
            "Save the itinerary after edits so route and budget data can be recalculated.",
            "If a day feels too dense, remove one attraction before changing meal and hotel structure.",
        ]
        if live_context.get("weather"):
            tips[0] = "A live weather snapshot was available, so outdoor stops should still be checked before departure."

        return {
            "planner_mode": "demo",
            "title": f"{payload.destination} {day_count}-day smart itinerary",
            "overview": (
                profile.get("travel_focus")
                or f"A balanced itinerary for {payload.destination} built around the user's preferences and editable route structure."
            ),
            "travel_tips": tips,
            "hotel_recommendations": hotels,
            "restaurant_recommendations": restaurants,
            "days": days,
        }

    def _is_destination_aligned(self, result: dict[str, Any], destination: str) -> bool:
        requested_city = self._resolve_city_key(destination)
        serialized = json.dumps(result, ensure_ascii=False)

        if requested_city and requested_city in serialized:
            return True

        for city in KNOWN_CITIES:
            if city != requested_city and city in serialized:
                return False

        return True

    def _resolve_city_key(self, destination: str) -> str:
        for city in KNOWN_CITIES:
            if city in destination:
                return city
        return destination[:2]
