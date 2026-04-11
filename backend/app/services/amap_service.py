from __future__ import annotations

import math
from typing import Any

import httpx

from app.runtime_settings import get_runtime_settings

AMAP_GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"
AMAP_WEATHER_URL = "https://restapi.amap.com/v3/weather/weatherInfo"
AMAP_PLACE_TEXT_URL = "https://restapi.amap.com/v3/place/text"
AMAP_WALKING_URL = "https://restapi.amap.com/v3/direction/walking"
AMAP_DRIVING_URL = "https://restapi.amap.com/v3/direction/driving"


class AmapService:
    def has_api_key(self) -> bool:
        return bool(get_runtime_settings().amap_web_key)

    def get_api_key(self) -> str:
        return get_runtime_settings().amap_web_key

    async def geocode_place(self, query: str, city: str | None = None) -> dict[str, Any] | None:
        key = self.get_api_key()
        if not key or not query.strip():
            return None

        params = {"key": key, "address": query.strip()}
        if city:
            params["city"] = city

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(AMAP_GEOCODE_URL, params=params)
            response.raise_for_status()
            data = response.json()

        geocodes = data.get("geocodes") or []
        if data.get("status") != "1" or not geocodes:
            return None

        geocode = geocodes[0]
        coordinate = self._parse_location(geocode.get("location"))
        if not coordinate:
            return None

        return {
            "query": query,
            "formatted_address": geocode.get("formatted_address") or query,
            "province": geocode.get("province") or "",
            "city": geocode.get("city") or city or "",
            "district": geocode.get("district") or "",
            "adcode": geocode.get("adcode") or "",
            "location": coordinate,
        }

    async def get_weather(self, destination: str) -> dict[str, Any] | None:
        key = self.get_api_key()
        if not key or not destination.strip():
            return None

        geocode = await self.geocode_place(destination)
        if not geocode:
            return None

        city_token = str(geocode.get("adcode") or geocode.get("city") or destination).strip()
        params = {"key": key, "city": city_token, "extensions": "all"}

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(AMAP_WEATHER_URL, params=params)
            response.raise_for_status()
            data = response.json()

        forecasts = data.get("forecasts") or []
        if data.get("status") != "1" or not forecasts:
            return None

        forecast = forecasts[0]
        casts = forecast.get("casts") or []
        return {
            "destination": destination,
            "province": forecast.get("province") or geocode.get("province") or "",
            "city": forecast.get("city") or geocode.get("city") or "",
            "report_time": forecast.get("reporttime") or "",
            "casts": casts[:4],
        }

    async def search_pois(
        self,
        *,
        keywords: str,
        city: str | None = None,
        limit: int = 8,
        citylimit: bool = True,
    ) -> list[dict[str, Any]]:
        key = self.get_api_key()
        if not key or not keywords.strip():
            return []

        params = {
            "key": key,
            "keywords": keywords.strip(),
            "offset": max(1, min(limit, 20)),
            "page": 1,
            "extensions": "all",
            "citylimit": "true" if citylimit else "false",
        }
        if city:
            params["city"] = city

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(AMAP_PLACE_TEXT_URL, params=params)
            response.raise_for_status()
            data = response.json()

        pois = data.get("pois") or []
        normalized: list[dict[str, Any]] = []
        for poi in pois[:limit]:
            normalized.append(
                {
                    "id": poi.get("id") or "",
                    "name": poi.get("name") or "",
                    "address": poi.get("address") or "",
                    "type": poi.get("type") or "",
                    "business_area": poi.get("business_area") or "",
                    "tel": poi.get("tel") or "",
                    "location": self._parse_location(poi.get("location")),
                    "photos": [
                        photo.get("url")
                        for photo in (poi.get("photos") or [])
                        if photo.get("url")
                    ],
                }
            )
        return normalized

    async def get_route(
        self,
        *,
        origin: str | dict[str, Any],
        destination: str | dict[str, Any],
        city: str | None = None,
        mode: str = "walking",
    ) -> dict[str, Any] | None:
        key = self.get_api_key()
        start = await self._resolve_coordinate(origin, city)
        end = await self._resolve_coordinate(destination, city)
        if not start or not end:
            return None

        normalized_mode = self._normalize_route_mode(mode)
        if key and normalized_mode in {"walking", "driving"}:
            routed = await self._fetch_route_from_amap(
                key=key,
                start=start,
                end=end,
                mode=normalized_mode,
            )
            if routed:
                return routed

        distance_km = self._haversine(start["lat"], start["lng"], end["lat"], end["lng"])
        duration_minutes = max(5, int(distance_km / self._speed_for_mode(normalized_mode) * 60))
        return {
            "mode": self._display_mode(normalized_mode),
            "distance_km": round(distance_km, 1),
            "duration_minutes": duration_minutes,
            "summary": "Route estimated locally because a live route was not available.",
            "polyline": [start, end],
            "origin": start,
            "destination": end,
        }

    async def _resolve_coordinate(
        self,
        value: str | dict[str, Any],
        city: str | None,
    ) -> dict[str, float] | None:
        if isinstance(value, dict):
            if {"lat", "lng"} <= set(value):
                return {"lat": float(value["lat"]), "lng": float(value["lng"])}
            if "location" in value and isinstance(value["location"], dict):
                location = value["location"]
                if {"lat", "lng"} <= set(location):
                    return {"lat": float(location["lat"]), "lng": float(location["lng"])}

        if isinstance(value, str):
            stripped = value.strip()
            parsed = self._parse_location(stripped)
            if parsed:
                return parsed
            geocode = await self.geocode_place(stripped, city=city)
            if geocode and geocode.get("location"):
                return geocode["location"]

        return None

    async def _fetch_route_from_amap(
        self,
        *,
        key: str,
        start: dict[str, float],
        end: dict[str, float],
        mode: str,
    ) -> dict[str, Any] | None:
        url = AMAP_WALKING_URL if mode == "walking" else AMAP_DRIVING_URL
        params = {
            "key": key,
            "origin": f"{start['lng']},{start['lat']}",
            "destination": f"{end['lng']},{end['lat']}",
            "extensions": "all",
        }

        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            data = response.json()

        route = data.get("route") or {}
        paths = route.get("paths") or []
        if data.get("status") != "1" or not paths:
            return None

        path = paths[0]
        duration_minutes = max(1, int(float(path.get("duration", 0)) / 60))
        distance_km = round(float(path.get("distance", 0)) / 1000, 1)
        decoded_polyline: list[dict[str, float]] = []

        for step in path.get("steps") or []:
            for pair in str(step.get("polyline", "")).split(";"):
                location = self._parse_location(pair)
                if location:
                    decoded_polyline.append(location)

        if not decoded_polyline:
            decoded_polyline = [start, end]

        return {
            "mode": self._display_mode(mode),
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "summary": "Route fetched from Amap live directions.",
            "polyline": decoded_polyline,
            "origin": start,
            "destination": end,
        }

    def _normalize_route_mode(self, mode: str) -> str:
        lowered = mode.lower()
        if lowered in {"taxi", "driving", "drive"}:
            return "driving"
        if lowered in {"public", "transit"}:
            return "public"
        return "walking"

    def _display_mode(self, mode: str) -> str:
        mapping = {
            "walking": "walking",
            "driving": "driving",
            "public": "public transit",
        }
        return mapping.get(mode, mode)

    def _speed_for_mode(self, mode: str) -> float:
        if mode == "walking":
            return 4.5
        if mode == "public":
            return 18.0
        return 28.0

    def _parse_location(self, value: Any) -> dict[str, float] | None:
        if not isinstance(value, str) or "," not in value:
            return None
        left, right = value.split(",", 1)
        try:
            lng = float(left)
            lat = float(right)
        except ValueError:
            return None
        return {"lat": lat, "lng": lng}

    def _haversine(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        radius = 6371
        d_lat = math.radians(lat2 - lat1)
        d_lng = math.radians(lng2 - lng1)
        a = (
            math.sin(d_lat / 2) ** 2
            + math.cos(math.radians(lat1))
            * math.cos(math.radians(lat2))
            * math.sin(d_lng / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return radius * c
