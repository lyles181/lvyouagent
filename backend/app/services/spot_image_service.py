from __future__ import annotations

import asyncio
from typing import Any

import httpx

from app.agents.llm_client import LLMClient
from app.runtime_settings import get_runtime_settings

AMAP_PLACE_TEXT_URL = "https://restapi.amap.com/v3/place/text"
OPENVERSE_URL = "https://api.openverse.org/v1/images/"


class SpotImageService:
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    async def enrich_plan_images(
        self,
        plan: dict[str, Any],
        *,
        destination: str,
    ) -> dict[str, Any]:
        candidates: list[dict[str, Any]] = []
        item_refs: dict[str, dict[str, Any]] = {}

        for day in plan.get("days", []):
            for item in day.get("items", []):
                if item.get("category") not in {"sight", "activity"}:
                    continue
                if item.get("image_url"):
                    continue

                item_id = str(item.get("id") or "")
                if not item_id:
                    continue

                payload = {
                    "id": item_id,
                    "name": item.get("name", ""),
                    "address": item.get("address", ""),
                    "description": item.get("description", ""),
                }
                candidates.append(payload)
                item_refs[item_id] = item

        if not candidates:
            return plan

        queries = await self._build_queries(destination, candidates)
        settings = get_runtime_settings()

        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            tasks = [
                self._search_real_image(
                    client,
                    destination=destination,
                    candidate=candidate,
                    query=queries.get(candidate["id"]) or "",
                    amap_key=settings.amap_web_key,
                )
                for candidate in candidates
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)

        for candidate, result in zip(candidates, results, strict=False):
            if isinstance(result, Exception) or not result:
                continue
            item_refs[candidate["id"]]["image_url"] = result

        return plan

    def has_missing_images(self, plan: dict[str, Any]) -> bool:
        for day in plan.get("days", []):
            for item in day.get("items", []):
                if item.get("category") in {"sight", "activity"} and not item.get("image_url"):
                    return True
        return False

    async def _build_queries(
        self,
        destination: str,
        candidates: list[dict[str, Any]],
    ) -> dict[str, str]:
        if not self.llm_client.available:
            return {}

        system_prompt = (
            "You help search for real scenic photos. "
            "Given a destination, spot name, and address, return better search queries for finding real-world place photos. "
            "Do not generate images. Return JSON only."
        )
        user_prompt = f"""
Return JSON in this shape:
{{
  "queries": [
    {{
      "id": "item id",
      "search_query": "search query for real scenic photos"
    }}
  ]
}}

Destination: {destination}
Candidates: {candidates}
"""

        try:
            data = await self.llm_client.complete_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.2,
            )
        except Exception:
            return {}

        mapping: dict[str, str] = {}
        for item in data.get("queries") or []:
            item_id = str(item.get("id") or "")
            query = str(item.get("search_query") or "").strip()
            if item_id and query:
                mapping[item_id] = query
        return mapping

    async def _search_real_image(
        self,
        client: httpx.AsyncClient,
        *,
        destination: str,
        candidate: dict[str, Any],
        query: str,
        amap_key: str,
    ) -> str | None:
        amap = await self._search_amap_photo(
            client,
            destination=destination,
            candidate=candidate,
            query=query,
            amap_key=amap_key,
        )
        if amap:
            return amap

        return await self._search_openverse(
            client,
            query=query or self._fallback_query(destination, candidate),
        )

    async def _search_amap_photo(
        self,
        client: httpx.AsyncClient,
        *,
        destination: str,
        candidate: dict[str, Any],
        query: str,
        amap_key: str,
    ) -> str | None:
        if not amap_key:
            return None

        search_terms = [
            str(candidate.get("name") or "").strip(),
            f"{destination} {candidate.get('name', '')}".strip(),
        ]
        if query:
            search_terms.append(query)

        tried: set[str] = set()
        for term in search_terms:
            cleaned = term.strip()
            if not cleaned or cleaned in tried:
                continue
            tried.add(cleaned)

            params = {
                "key": amap_key,
                "keywords": cleaned,
                "city": destination,
                "citylimit": "false",
                "offset": 3,
                "page": 1,
                "extensions": "all",
            }
            response = await client.get(AMAP_PLACE_TEXT_URL, params=params)
            response.raise_for_status()
            data = response.json()
            pois = data.get("pois") or []
            for poi in pois:
                photos = poi.get("photos") or []
                if photos:
                    url = photos[0].get("url")
                    if url:
                        return str(url)

        return None

    async def _search_openverse(self, client: httpx.AsyncClient, *, query: str) -> str | None:
        if not query:
            return None
        params = {"q": query, "page_size": 1, "license_type": "all"}
        try:
            response = await client.get(OPENVERSE_URL, params=params)
            response.raise_for_status()
        except Exception:
            return None

        data = response.json()
        results = data.get("results") or []
        if not results:
            return None

        top = results[0]
        return top.get("thumbnail") or top.get("url")

    def _fallback_query(self, destination: str, candidate: dict[str, Any]) -> str:
        parts = [
            destination,
            str(candidate.get("name") or ""),
            str(candidate.get("address") or ""),
        ]
        return " ".join(part for part in parts if part).strip()
