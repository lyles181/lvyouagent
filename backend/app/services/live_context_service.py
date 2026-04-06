from __future__ import annotations

from datetime import datetime
from typing import Any

import httpx

from app.runtime_settings import get_runtime_settings
from app.schemas import TripPlanningRequest

AMAP_GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"
AMAP_WEATHER_URL = "https://restapi.amap.com/v3/weather/weatherInfo"
AMAP_PLACE_TEXT_URL = "https://restapi.amap.com/v3/place/text"


class LiveContextService:
    async def build_context(self, payload: TripPlanningRequest) -> dict[str, Any]:
        settings = get_runtime_settings()
        context: dict[str, Any] = {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "destination": payload.destination,
            "live_data_enabled": False,
            "weather": None,
            "attractions": [],
            "foods": [],
        }

        if not settings.amap_web_key:
            context["message"] = "未配置高德 Web Service Key，已跳过实时天气和 POI 搜索。"
            return context

        try:
            city_info = await self._geocode_city(settings.amap_web_key, payload.destination)
            city_name = str(city_info.get("city") or payload.destination)
            adcode = str(city_info.get("adcode") or "")

            weather = await self._fetch_weather(settings.amap_web_key, adcode or city_name)
            attractions = await self._search_places(
                settings.amap_web_key,
                city_name,
                f"{payload.destination} 景点",
            )
            foods = await self._search_places(
                settings.amap_web_key,
                city_name,
                f"{payload.destination} {' '.join(payload.food_preferences[:2]) or '美食'}",
            )

            context.update(
                {
                    "live_data_enabled": True,
                    "city_name": city_name,
                    "adcode": adcode,
                    "weather": weather,
                    "attractions": attractions[:6],
                    "foods": foods[:6],
                }
            )
            return context
        except Exception as error:
            context["message"] = f"实时数据拉取失败，已退回普通模式：{error}"
            return context

    async def _geocode_city(self, key: str, destination: str) -> dict[str, Any]:
        params = {"key": key, "address": destination}
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(AMAP_GEOCODE_URL, params=params)
            response.raise_for_status()
            data = response.json()

        geocodes = data.get("geocodes") or []
        return geocodes[0] if geocodes else {}

    async def _fetch_weather(self, key: str, city: str) -> dict[str, Any] | None:
        if not city:
            return None

        params = {"key": key, "city": city, "extensions": "all"}
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(AMAP_WEATHER_URL, params=params)
            response.raise_for_status()
            data = response.json()

        forecasts = data.get("forecasts") or []
        if not forecasts:
            return None

        casts = forecasts[0].get("casts") or []
        return {
            "province": forecasts[0].get("province"),
            "city": forecasts[0].get("city"),
            "report_time": forecasts[0].get("reporttime"),
            "casts": casts[:4],
        }

    async def _search_places(self, key: str, city: str, keywords: str) -> list[dict[str, Any]]:
        params = {
            "key": key,
            "keywords": keywords,
            "city": city,
            "citylimit": "true",
            "offset": 8,
            "page": 1,
            "extensions": "base",
        }
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(AMAP_PLACE_TEXT_URL, params=params)
            response.raise_for_status()
            data = response.json()

        pois = data.get("pois") or []
        normalized: list[dict[str, Any]] = []
        for poi in pois:
            normalized.append(
                {
                    "name": poi.get("name"),
                    "address": poi.get("address"),
                    "type": poi.get("type"),
                    "tel": poi.get("tel"),
                    "location": poi.get("location"),
                    "business_area": poi.get("business_area"),
                }
            )
        return normalized
