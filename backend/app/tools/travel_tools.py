from __future__ import annotations

from typing import Any

from app.services.amap_service import AmapService


class TravelToolKit:
    def __init__(self) -> None:
        self.amap_service = AmapService()

    @property
    def definitions(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_weather",
                    "description": "Get live weather forecast for a destination city.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "destination": {
                                "type": "string",
                                "description": "Destination city or area in natural language.",
                            }
                        },
                        "required": ["destination"],
                        "additionalProperties": False,
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "search_pois",
                    "description": "Search nearby attractions, cafes, restaurants, or other POIs in a city.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "keywords": {
                                "type": "string",
                                "description": "Keywords such as museum, cafe, night view, park, food street.",
                            },
                            "city": {
                                "type": "string",
                                "description": "City name used to limit search scope.",
                            },
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of POIs to return.",
                                "minimum": 1,
                                "maximum": 10,
                            },
                        },
                        "required": ["keywords", "city"],
                        "additionalProperties": False,
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "geocode_place",
                    "description": "Convert a place name or address into coordinates.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Place name or address to geocode.",
                            },
                            "city": {
                                "type": "string",
                                "description": "Optional city hint to improve accuracy.",
                            },
                        },
                        "required": ["query"],
                        "additionalProperties": False,
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_route",
                    "description": "Get route distance and duration between two places or coordinates.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "origin": {
                                "type": "string",
                                "description": "Start place name, address, or lng,lat text.",
                            },
                            "destination": {
                                "type": "string",
                                "description": "End place name, address, or lng,lat text.",
                            },
                            "city": {
                                "type": "string",
                                "description": "Optional city hint for geocoding.",
                            },
                            "mode": {
                                "type": "string",
                                "enum": ["walking", "public", "taxi", "driving"],
                                "description": "Preferred route mode.",
                            },
                        },
                        "required": ["origin", "destination"],
                        "additionalProperties": False,
                    },
                },
            },
        ]

    async def call(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        try:
            if name == "get_weather":
                return await self._get_weather(arguments)
            if name == "search_pois":
                return await self._search_pois(arguments)
            if name == "geocode_place":
                return await self._geocode_place(arguments)
            if name == "get_route":
                return await self._get_route(arguments)
            return {"ok": False, "error": f"Unknown tool: {name}"}
        except Exception as error:  # pragma: no cover - network/runtime dependent
            return {"ok": False, "error": str(error), "tool": name}

    async def _get_weather(self, arguments: dict[str, Any]) -> dict[str, Any]:
        destination = str(arguments.get("destination") or "").strip()
        if not destination:
            return {"ok": False, "error": "destination is required"}

        if not self.amap_service.has_api_key():
            return {"ok": False, "error": "Amap Web Service Key is not configured."}

        weather = await self.amap_service.get_weather(destination)
        return {"ok": bool(weather), "destination": destination, "weather": weather}

    async def _search_pois(self, arguments: dict[str, Any]) -> dict[str, Any]:
        keywords = str(arguments.get("keywords") or "").strip()
        city = str(arguments.get("city") or "").strip()
        limit = int(arguments.get("limit") or 6)

        if not keywords or not city:
            return {"ok": False, "error": "keywords and city are required"}
        if not self.amap_service.has_api_key():
            return {"ok": False, "error": "Amap Web Service Key is not configured."}

        pois = await self.amap_service.search_pois(keywords=keywords, city=city, limit=limit)
        return {
            "ok": True,
            "keywords": keywords,
            "city": city,
            "results": pois,
        }

    async def _geocode_place(self, arguments: dict[str, Any]) -> dict[str, Any]:
        query = str(arguments.get("query") or "").strip()
        city = str(arguments.get("city") or "").strip() or None

        if not query:
            return {"ok": False, "error": "query is required"}
        if not self.amap_service.has_api_key():
            return {"ok": False, "error": "Amap Web Service Key is not configured."}

        result = await self.amap_service.geocode_place(query, city=city)
        return {"ok": bool(result), "query": query, "result": result}

    async def _get_route(self, arguments: dict[str, Any]) -> dict[str, Any]:
        origin = str(arguments.get("origin") or "").strip()
        destination = str(arguments.get("destination") or "").strip()
        city = str(arguments.get("city") or "").strip() or None
        mode = str(arguments.get("mode") or "walking")

        if not origin or not destination:
            return {"ok": False, "error": "origin and destination are required"}
        if not self.amap_service.has_api_key():
            return {"ok": False, "error": "Amap Web Service Key is not configured."}

        route = await self.amap_service.get_route(
            origin=origin,
            destination=destination,
            city=city,
            mode=mode,
        )
        return {
            "ok": bool(route),
            "origin": origin,
            "destination": destination,
            "city": city,
            "mode": mode,
            "route": route,
        }
