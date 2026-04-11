from __future__ import annotations

from datetime import datetime
from typing import Any

from app.schemas import TripPlanningRequest
from app.services.amap_service import AmapService


class LiveContextService:
    def __init__(self) -> None:
        self.amap_service = AmapService()

    async def build_context(self, payload: TripPlanningRequest) -> dict[str, Any]:
        context: dict[str, Any] = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "destination": payload.destination,
            "live_data_enabled": False,
            "weather": None,
            "attractions": [],
            "foods": [],
        }

        if not self.amap_service.has_api_key():
            context["message"] = "Amap Web Service Key is not configured, so live data was skipped."
            return context

        try:
            city_info = await self.amap_service.geocode_place(payload.destination)
            city_name = ""
            if city_info:
                city_name = str(city_info.get("city") or payload.destination)

            weather = await self.amap_service.get_weather(payload.destination)
            attractions = await self.amap_service.search_pois(
                keywords=f"{payload.destination} attractions",
                city=city_name or payload.destination,
                limit=6,
            )
            foods = await self.amap_service.search_pois(
                keywords=f"{payload.destination} {' '.join(payload.food_preferences[:2]) or 'food'}",
                city=city_name or payload.destination,
                limit=6,
            )

            context.update(
                {
                    "live_data_enabled": True,
                    "city_name": city_name or payload.destination,
                    "adcode": str((city_info or {}).get("adcode") or ""),
                    "weather": weather,
                    "attractions": attractions,
                    "foods": foods,
                }
            )
            return context
        except Exception as error:  # pragma: no cover - network/runtime dependent
            context["message"] = f"Failed to fetch live data, fell back to normal mode: {error}"
            return context
