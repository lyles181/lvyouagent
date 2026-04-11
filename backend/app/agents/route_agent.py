from __future__ import annotations

import hashlib
from typing import Any

from app.agents.base import BaseAgent
from app.services.amap_service import AmapService

CITY_CENTERS = {
    "beijing": {"match": "北京", "lat": 39.9042, "lng": 116.4074},
    "shanghai": {"match": "上海", "lat": 31.2304, "lng": 121.4737},
    "hangzhou": {"match": "杭州", "lat": 30.2741, "lng": 120.1551},
    "chengdu": {"match": "成都", "lat": 30.5728, "lng": 104.0668},
    "xian": {"match": "西安", "lat": 34.3416, "lng": 108.9398},
    "guangzhou": {"match": "广州", "lat": 23.1291, "lng": 113.2644},
    "shenzhen": {"match": "深圳", "lat": 22.5431, "lng": 114.0579},
}


class RouteAgent(BaseAgent):
    def __init__(self, llm_client):
        super().__init__(llm_client)
        self.amap_service = AmapService()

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
                            "name": item.get("name", "Unnamed stop"),
                            "category": item.get("category", "activity"),
                            "day_index": day_index,
                            "label": f"D{day_index + 1}-{item_index + 1}",
                            "coordinate": coordinate,
                        }
                    )
            day["route"] = await self._build_day_route(items, destination, preferred_transport)

        plan["map_points"] = map_points
        plan.setdefault("agent_insights", {})
        plan["agent_insights"]["routing_summary"] = (
            "Map points and route segments were recalculated from the current itinerary order."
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

        query = str(item.get("address") or f"{destination} {item.get('name', '')}").strip()
        geocoded = await self.amap_service.geocode_place(query, city=destination)
        if geocoded and geocoded.get("location"):
            return geocoded["location"]

        return self._fallback_coordinate(
            destination=destination,
            seed_text=str(item.get("name") or "stop"),
        )

    async def _build_day_route(
        self,
        items: list[dict[str, Any]],
        destination: str,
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
                destination=destination,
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
        destination: str,
        preferred_transport: str,
    ) -> dict[str, Any]:
        start = start_item["coordinate"]
        end = end_item["coordinate"]
        route = await self.amap_service.get_route(
            origin=start,
            destination=end,
            city=destination,
            mode=preferred_transport,
        )

        if not route:
            route = {
                "mode": "walking",
                "distance_km": 0,
                "duration_minutes": 0,
                "summary": "Route data unavailable.",
                "polyline": [start, end],
            }

        return {
            "from_name": start_item.get("name", "Start"),
            "to_name": end_item.get("name", "End"),
            "mode": route.get("mode", "walking"),
            "distance_km": float(route.get("distance_km") or 0),
            "duration_minutes": int(route.get("duration_minutes") or 0),
            "summary": str(route.get("summary") or ""),
            "polyline": route.get("polyline") or [start, end],
        }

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
        for item in CITY_CENTERS.values():
            if item["match"] in destination:
                return {"lat": item["lat"], "lng": item["lng"]}
        shanghai = CITY_CENTERS["shanghai"]
        return {"lat": shanghai["lat"], "lng": shanghai["lng"]}
