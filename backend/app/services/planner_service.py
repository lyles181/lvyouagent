from __future__ import annotations

from copy import deepcopy
from datetime import date, timedelta
from typing import Any

from app.agents.budget_agent import BudgetAgent
from app.agents.itinerary_agent import ItineraryAgent
from app.agents.llm_client import LLMClient
from app.agents.preference_agent import PreferenceAgent
from app.agents.route_agent import RouteAgent
from app.schemas import TripPlanningRequest
from app.services.live_context_service import LiveContextService
from app.services.spot_image_service import SpotImageService


class PlannerService:
    TIME_SLOTS = [
        ("09:00", "11:00", 2.0),
        ("11:30", "13:00", 1.5),
        ("14:00", "16:30", 2.5),
        ("17:00", "18:30", 1.5),
        ("20:00", "21:00", 1.0),
    ]

    def __init__(self) -> None:
        llm_client = LLMClient()
        self.llm_client = llm_client
        self.preference_agent = PreferenceAgent(llm_client)
        self.itinerary_agent = ItineraryAgent(llm_client)
        self.route_agent = RouteAgent(llm_client)
        self.budget_agent = BudgetAgent(llm_client)
        self.live_context_service = LiveContextService()
        self.spot_image_service = SpotImageService(llm_client)

    async def generate_trip(self, payload: TripPlanningRequest) -> dict[str, Any]:
        live_context = await self.live_context_service.build_context(payload)
        profile = await self.preference_agent.analyze(payload, live_context)
        raw_plan = await self.itinerary_agent.plan(payload, profile, live_context)
        normalized = self._normalize_plan(raw_plan, payload, profile)
        enriched = await self.route_agent.enrich(
            normalized,
            destination=payload.destination,
            preferred_transport=payload.preferred_transport,
        )
        with_images = await self.spot_image_service.enrich_plan_images(
            enriched,
            destination=payload.destination,
        )
        return self.budget_agent.recalculate(with_images)

    async def refresh_trip(self, plan: dict[str, Any]) -> dict[str, Any]:
        payload = self._payload_from_plan(plan)
        profile = {
            "travel_focus": plan.get("agent_insights", {}).get("preference_summary", ""),
            "cost_strategy": plan.get("agent_insights", {}).get("budget_strategy", ""),
        }
        normalized = self._normalize_plan(plan, payload, profile)
        enriched = await self.route_agent.enrich(
            normalized,
            destination=payload.destination,
            preferred_transport=payload.preferred_transport,
        )
        with_images = await self.spot_image_service.enrich_plan_images(
            enriched,
            destination=payload.destination,
        )
        return self.budget_agent.recalculate(with_images)

    async def enrich_existing_trip_images(self, plan: dict[str, Any]) -> dict[str, Any]:
        payload = self._payload_from_plan(plan)
        normalized = deepcopy(plan)
        enriched = await self.route_agent.enrich(
            normalized,
            destination=payload.destination,
            preferred_transport=payload.preferred_transport,
        )
        with_images = await self.spot_image_service.enrich_plan_images(
            enriched,
            destination=payload.destination,
        )
        return self.budget_agent.recalculate(with_images)

    def _payload_from_plan(self, plan: dict[str, Any]) -> TripPlanningRequest:
        return TripPlanningRequest(
            destination=str(plan.get("destination") or "Destination"),
            start_date=self._parse_date(plan.get("start_date")),
            end_date=self._parse_date(plan.get("end_date")),
            travelers=max(1, int(plan.get("travelers") or 1)),
            budget_level=str(plan.get("budget_level") or "balanced"),
            budget_amount_per_person=self._optional_number(plan.get("budget_amount_per_person")),
            interests=list(plan.get("interests") or []),
            interests_text=str(plan.get("interests_text") or ""),
            preferred_transport=str(plan.get("preferred_transport") or "mixed"),
            food_preferences=list(plan.get("food_preferences") or []),
            food_preferences_text=str(plan.get("food_preferences_text") or ""),
            hotel_style=str(plan.get("hotel_style") or "design hotel"),
            pace=str(plan.get("pace") or "balanced"),
            notes=str(plan.get("notes") or ""),
            user_prompt=str(plan.get("user_prompt") or ""),
        )

    def _normalize_plan(
        self,
        raw_plan: dict[str, Any] | None,
        payload: TripPlanningRequest,
        profile: dict[str, Any],
    ) -> dict[str, Any]:
        plan = deepcopy(raw_plan or {})
        day_count = (payload.end_date - payload.start_date).days + 1
        dates = [payload.start_date + timedelta(days=index) for index in range(day_count)]

        hotels = self._normalize_hotel_recommendations(plan.get("hotel_recommendations"), payload)
        restaurants = self._normalize_restaurant_recommendations(
            plan.get("restaurant_recommendations"),
            payload,
        )
        raw_days = plan.get("days") or []

        days: list[dict[str, Any]] = []
        for day_index, current_date in enumerate(dates):
            raw_day = raw_days[day_index] if day_index < len(raw_days) else {}
            items = [
                self._normalize_item(item, day_index, item_index, payload)
                for item_index, item in enumerate(raw_day.get("items") or [])
            ]

            if not any(item["category"] == "food" for item in items):
                restaurant = restaurants[day_index % len(restaurants)]
                items.append(self._build_food_item(restaurant, day_index, len(items)))

            if not any(item["category"] == "hotel" for item in items):
                hotel = hotels[day_index % len(hotels)]
                items.append(self._build_hotel_item(hotel, day_index, len(items)))

            days.append(
                {
                    "date": current_date.isoformat(),
                    "theme": raw_day.get("theme") or f"Day {day_index + 1} route",
                    "summary": raw_day.get("summary")
                    or f"A destination-aligned day in {payload.destination} with editable stops and readable pacing.",
                    "items": items,
                    "route": {"center": None, "segments": [], "polyline": []},
                }
            )

        preference_summary = (
            profile.get("travel_focus")
            or plan.get("agent_insights", {}).get("preference_summary")
            or f"An itinerary for {payload.destination} that balances preferences, budget, and routing."
        )

        planner_mode = str(
            plan.get("planner_mode")
            or (self.llm_client.active_provider if self.llm_client.available else "demo")
        )

        return {
            "planner_mode": planner_mode,
            "title": str(plan.get("title") or f"{payload.destination} {day_count}-day smart itinerary"),
            "destination": payload.destination,
            "start_date": payload.start_date.isoformat(),
            "end_date": payload.end_date.isoformat(),
            "travelers": payload.travelers,
            "budget_level": payload.budget_level,
            "budget_amount_per_person": payload.budget_amount_per_person,
            "preferred_transport": payload.preferred_transport,
            "pace": payload.pace,
            "interests": payload.interests,
            "interests_text": payload.interests_text,
            "food_preferences": payload.food_preferences,
            "food_preferences_text": payload.food_preferences_text,
            "hotel_style": payload.hotel_style,
            "notes": payload.notes,
            "user_prompt": payload.user_prompt,
            "overview": str(plan.get("overview") or preference_summary),
            "travel_tips": self._normalize_tips(plan.get("travel_tips"), payload),
            "hotel_recommendations": hotels,
            "restaurant_recommendations": restaurants,
            "days": days,
            "map_points": [],
            "budget": {
                "ticket": 0,
                "dining": 0,
                "hotel": 0,
                "transport": 0,
                "other": 0,
                "total": 0,
                "per_person": 0,
            },
            "agent_insights": {
                "preference_summary": preference_summary,
                "routing_summary": plan.get("agent_insights", {}).get("routing_summary", ""),
                "budget_strategy": profile.get("cost_strategy")
                or plan.get("agent_insights", {}).get("budget_strategy", ""),
            },
        }

    def _normalize_item(
        self,
        item: dict[str, Any],
        day_index: int,
        item_index: int,
        payload: TripPlanningRequest,
    ) -> dict[str, Any]:
        time_slot = self.TIME_SLOTS[min(item_index, len(self.TIME_SLOTS) - 1)]
        costs = item.get("costs") or {}
        category = self._normalize_category(str(item.get("category") or "activity"))

        coordinate = item.get("coordinate")
        parsed_coordinate = None
        if isinstance(coordinate, dict) and {"lat", "lng"} <= set(coordinate):
            parsed_coordinate = {
                "lat": float(coordinate["lat"]),
                "lng": float(coordinate["lng"]),
            }

        return {
            "id": str(item.get("id") or f"d{day_index + 1}-{item_index + 1}"),
            "name": str(item.get("name") or f"Stop {item_index + 1}"),
            "category": category,
            "address": str(item.get("address") or payload.destination),
            "description": str(
                item.get("description")
                or "Editable itinerary item. Update the description if you want a more specific focus."
            ),
            "start_time": str(item.get("start_time") or time_slot[0]),
            "end_time": str(item.get("end_time") or time_slot[1]),
            "duration_hours": self._number(item.get("duration_hours"), time_slot[2]),
            "costs": {
                "ticket": self._number(
                    costs.get("ticket"),
                    self._default_cost(category, "ticket", payload),
                ),
                "dining": self._number(
                    costs.get("dining"),
                    self._default_cost(category, "dining", payload),
                ),
                "hotel": self._number(
                    costs.get("hotel"),
                    self._default_cost(category, "hotel", payload),
                ),
                "transport": self._number(
                    costs.get("transport"),
                    self._default_cost(category, "transport", payload),
                ),
                "other": self._number(costs.get("other"), 0),
            },
            "tags": [str(tag) for tag in item.get("tags") or []],
            "note": str(item.get("note") or ""),
            "image_url": str(item.get("image_url") or ""),
            "coordinate": parsed_coordinate,
        }

    def _normalize_category(self, category: str) -> str:
        lowered = category.lower()
        mapping = {
            "景点": "sight",
            "sight": "sight",
            "attraction": "sight",
            "food": "food",
            "restaurant": "food",
            "meal": "food",
            "餐饮": "food",
            "hotel": "hotel",
            "住宿": "hotel",
            "activity": "activity",
            "体验": "activity",
            "transport": "transport",
            "交通": "transport",
        }
        return mapping.get(lowered, "activity")

    def _normalize_hotel_recommendations(
        self,
        raw_hotels: Any,
        payload: TripPlanningRequest,
    ) -> list[dict[str, Any]]:
        hotels = list(raw_hotels or [])
        if not hotels:
            base_price = {"economy": 420, "balanced": 680, "premium": 1080}[payload.budget_level]
            hotels = [
                {
                    "name": f"{payload.destination} core district hotel",
                    "address": f"{payload.destination} city center",
                    "price_per_night": base_price,
                    "reason": "Good transport efficiency for multi-day itineraries.",
                },
                {
                    "name": f"{payload.destination} design stay",
                    "address": f"{payload.destination} lively central district",
                    "price_per_night": int(base_price * 1.18),
                    "reason": "A better fit when the user wants a more polished stay experience.",
                },
            ]

        return [
            {
                "name": str(hotel.get("name") or f"{payload.destination} comfortable hotel"),
                "address": str(hotel.get("address") or f"{payload.destination} central area"),
                "price_per_night": int(self._number(hotel.get("price_per_night"), 680)),
                "reason": str(hotel.get("reason") or "Convenient base for major attractions."),
            }
            for hotel in hotels[:5]
        ]

    def _normalize_restaurant_recommendations(
        self,
        raw_restaurants: Any,
        payload: TripPlanningRequest,
    ) -> list[dict[str, Any]]:
        restaurants = list(raw_restaurants or [])
        if not restaurants:
            base_budget = {"economy": 68, "balanced": 118, "premium": 198}[payload.budget_level]
            restaurants = [
                {
                    "name": f"{payload.destination} local restaurant",
                    "address": f"{payload.destination} central district",
                    "budget": base_budget,
                    "signature": "local signature dish",
                    "reason": "A dependable local meal stop that fits the main route.",
                },
                {
                    "name": f"{payload.destination} popular cafe",
                    "address": f"{payload.destination} walkable neighborhood",
                    "budget": int(base_budget * 0.8),
                    "signature": "light meal or dessert",
                    "reason": "Useful as a lighter stop in a more relaxed time slot.",
                },
            ]

        return [
            {
                "name": str(restaurant.get("name") or f"{payload.destination} featured restaurant"),
                "address": str(restaurant.get("address") or f"{payload.destination} core area"),
                "budget": int(self._number(restaurant.get("budget"), 108)),
                "signature": str(restaurant.get("signature") or "recommended dish"),
                "reason": str(restaurant.get("reason") or "Fits the route and local food goal."),
            }
            for restaurant in restaurants[:6]
        ]

    def _build_food_item(
        self,
        restaurant: dict[str, Any],
        day_index: int,
        item_index: int,
    ) -> dict[str, Any]:
        return {
            "id": f"d{day_index + 1}-{item_index + 1}",
            "name": restaurant["name"],
            "category": "food",
            "address": restaurant["address"],
            "description": f"Recommended meal: {restaurant.get('signature', 'local specialties')}",
            "start_time": "18:30",
            "end_time": "20:00",
            "duration_hours": 1.5,
            "costs": {
                "ticket": 0,
                "dining": restaurant["budget"],
                "hotel": 0,
                "transport": 15,
                "other": 0,
            },
            "tags": ["food", "route-friendly"],
            "note": restaurant["reason"],
            "image_url": "",
            "coordinate": None,
        }

    def _build_hotel_item(
        self,
        hotel: dict[str, Any],
        day_index: int,
        item_index: int,
    ) -> dict[str, Any]:
        return {
            "id": f"d{day_index + 1}-{item_index + 1}",
            "name": hotel["name"],
            "category": "hotel",
            "address": hotel["address"],
            "description": "End-of-day stay used as the base for the next morning.",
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
            "tags": ["hotel", "comfortable"],
            "note": hotel["reason"],
            "image_url": "",
            "coordinate": None,
        }

    def _normalize_tips(self, raw_tips: Any, payload: TripPlanningRequest) -> list[str]:
        tips = [str(item) for item in raw_tips or [] if str(item).strip()]
        if len(tips) >= 3:
            return tips[:5]

        tips.extend(
            [
                f"Popular stops in {payload.destination} may require advance booking.",
                "Save after edits so route and budget data stay in sync.",
                "If weather changes, move indoor stops earlier and outdoor stops to clearer time windows.",
            ]
        )
        return tips[:5]

    def _default_cost(self, category: str, bucket: str, payload: TripPlanningRequest) -> float:
        scale = {"economy": 0.85, "balanced": 1.0, "premium": 1.3}[payload.budget_level]
        base_table = {
            "sight": {"ticket": 60, "dining": 0, "hotel": 0, "transport": 18},
            "food": {"ticket": 0, "dining": 108, "hotel": 0, "transport": 15},
            "hotel": {"ticket": 0, "dining": 0, "hotel": 680, "transport": 0},
            "activity": {"ticket": 40, "dining": 0, "hotel": 0, "transport": 18},
            "transport": {"ticket": 0, "dining": 0, "hotel": 0, "transport": 28},
        }
        return round(base_table.get(category, base_table["activity"]).get(bucket, 0) * scale, 2)

    def _number(self, value: Any, default: float) -> float:
        try:
            return round(float(value), 2)
        except (TypeError, ValueError):
            return round(float(default), 2)

    def _optional_number(self, value: Any) -> float | None:
        try:
            if value in ("", None):
                return None
            return round(float(value), 2)
        except (TypeError, ValueError):
            return None

    def _parse_date(self, value: Any) -> date:
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            return date.fromisoformat(value)
        return date.today()
planner_service = PlannerService()
