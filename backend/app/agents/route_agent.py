from __future__ import annotations

import hashlib
import math
from typing import Any

import httpx

from app.agents.base import BaseAgent
from app.runtime_settings import get_runtime_settings

CITY_CENTERS = {
    "北京": {"lat": 39.9042, "lng": 116.4074},
    "上海": {"lat": 31.2304, "lng": 121.4737},
    "杭州": {"lat": 30.2741, "lng": 120.1551},
    "成都": {"lat": 30.5728, "lng": 104.0668},
    "西安": {"lat": 34.3416, "lng": 108.9398},
    "广州": {"lat": 23.1291, "lng": 113.2644},
    "深圳": {"lat": 22.5431, "lng": 114.0579},
}

AMAP_GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"
AMAP_WALKING_URL = "https://restapi.amap.com/v3/direction/walking"
AMAP_DRIVING_URL = "https://restapi.amap.com/v3/direction/driving"


class RouteAgent(BaseAgent):
    async def enrich(
        self,
        plan: dict[str, Any],
        *,
        destination: str,
        preferred_transport: str,
    ) -> dict[str, Any]:
        map_points: list[dict[str, Any]] = []

        for day_index, day in enumerate(plan.get("days", [])):
            items = day.get("items", [])
            for item_index, item in enumerate(items):
                coordinate = await self._resolve_coordinate(item, destination)
                if coordinate:
                    item["coordinate"] = coordinate
                    map_points.append(
                        {
                            "id": item.get("id") or f"d{day_index + 1}-{item_index + 1}",
                            "name": item.get("name", "未命名地点"),
                            "category": item.get("category", "activity"),
                            "day_index": day_index,
                            "label": f"D{day_index + 1}-{item_index + 1}",
                            "coordinate": coordinate,
                        }
                    )
            day["route"] = await self._build_day_route(items, preferred_transport)

        plan["map_points"] = map_points
        plan.setdefault("agent_insights", {})
        plan["agent_insights"]["routing_summary"] = (
            "系统已根据景点顺序自动生成地图点位与路线，编辑行程后保存即可重新计算顺路关系。"
        )
        return plan

    async def _resolve_coordinate(
        self,
        item: dict[str, Any],
        destination: str,
    ) -> dict[str, float] | None:
        existing = item.get("coordinate")
        if isinstance(existing, dict) and {"lat", "lng"} <= set(existing):
            return {"lat": float(existing["lat"]), "lng": float(existing["lng"])}

        settings = get_runtime_settings()
        query = str(item.get("address") or f"{destination}{item.get('name', '')}").strip()
        if settings.amap_web_key and query:
            geocoded = await self._geocode(settings.amap_web_key, query=query, city=destination)
            if geocoded:
                return geocoded

        return self._fallback_coordinate(
            destination=destination,
            seed_text=item.get("name", "行程点"),
        )

    async def _geocode(self, key: str, *, query: str, city: str) -> dict[str, float] | None:
        params = {"key": key, "address": query, "city": city}
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(AMAP_GEOCODE_URL, params=params)
            response.raise_for_status()
            data = response.json()

        geocodes = data.get("geocodes") or []
        if data.get("status") == "1" and geocodes:
            location = geocodes[0].get("location", "")
            if "," in location:
                lng, lat = location.split(",")
                return {"lat": float(lat), "lng": float(lng)}
        return None

    async def _build_day_route(
        self,
        items: list[dict[str, Any]],
        preferred_transport: str,
    ) -> dict[str, Any]:
        points = [item for item in items if item.get("coordinate")]
        if not points:
            return {"center": None, "segments": [], "polyline": []}

        segments: list[dict[str, Any]] = []
        polyline: list[dict[str, float]] = []
        lat_sum = 0.0
        lng_sum = 0.0

        for point in points:
            lat_sum += float(point["coordinate"]["lat"])
            lng_sum += float(point["coordinate"]["lng"])

        for index in range(len(points) - 1):
            segment = await self._build_segment(
                start_item=points[index],
                end_item=points[index + 1],
                preferred_transport=preferred_transport,
            )
            segments.append(segment)
            polyline.extend(segment["polyline"])

        if not polyline:
            polyline = [point["coordinate"] for point in points]

        center = {"lat": lat_sum / len(points), "lng": lng_sum / len(points)}
        return {"center": center, "segments": segments, "polyline": polyline}

    async def _build_segment(
        self,
        *,
        start_item: dict[str, Any],
        end_item: dict[str, Any],
        preferred_transport: str,
    ) -> dict[str, Any]:
        start = start_item["coordinate"]
        end = end_item["coordinate"]
        distance_km = self._haversine(start["lat"], start["lng"], end["lat"], end["lng"])
        mode = self._resolve_mode(distance_km, preferred_transport)

        settings = get_runtime_settings()
        if settings.amap_web_key and mode in {"walking", "driving"}:
            routed = await self._fetch_route(settings.amap_web_key, start=start, end=end, mode=mode)
            if routed:
                routed["from_name"] = start_item.get("name", "起点")
                routed["to_name"] = end_item.get("name", "终点")
                return routed

        duration_minutes = max(5, int(distance_km / self._speed_for_mode(mode) * 60))
        display_mode = {"walking": "步行", "driving": "驾车", "public": "公共交通"}[mode]
        return {
            "from_name": start_item.get("name", "起点"),
            "to_name": end_item.get("name", "终点"),
            "mode": display_mode,
            "distance_km": round(distance_km, 1),
            "duration_minutes": duration_minutes,
            "summary": f"建议通过{display_mode}前往，整体路线较顺。",
            "polyline": [start, end],
        }

    async def _fetch_route(
        self,
        key: str,
        *,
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
        async with httpx.AsyncClient(timeout=10.0) as client:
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
                if not pair or "," not in pair:
                    continue
                lng, lat = pair.split(",")
                decoded_polyline.append({"lat": float(lat), "lng": float(lng)})

        if not decoded_polyline:
            decoded_polyline = [start, end]

        return {
            "mode": "步行" if mode == "walking" else "驾车",
            "distance_km": distance_km,
            "duration_minutes": duration_minutes,
            "summary": "已基于高德地图服务生成路径。",
            "polyline": decoded_polyline,
        }

    def _resolve_mode(self, distance_km: float, preferred_transport: str) -> str:
        if preferred_transport == "walking":
            return "walking"
        if preferred_transport == "taxi":
            return "driving"
        if preferred_transport == "public":
            return "public"
        return "walking" if distance_km <= 2.0 else "driving"

    def _speed_for_mode(self, mode: str) -> float:
        if mode == "walking":
            return 4.5
        if mode == "public":
            return 18.0
        return 28.0

    def _fallback_coordinate(self, *, destination: str, seed_text: str) -> dict[str, float]:
        center = self._match_city_center(destination)
        digest = hashlib.md5(seed_text.encode("utf-8")).hexdigest()
        lat_offset = ((int(digest[:4], 16) / 65535) - 0.5) * 0.16
        lng_offset = ((int(digest[4:8], 16) / 65535) - 0.5) * 0.16
        return {
            "lat": round(center["lat"] + lat_offset, 6),
            "lng": round(center["lng"] + lng_offset, 6),
        }

    def _match_city_center(self, destination: str) -> dict[str, float]:
        for city, center in CITY_CENTERS.items():
            if city in destination:
                return center
        return CITY_CENTERS["上海"]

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
