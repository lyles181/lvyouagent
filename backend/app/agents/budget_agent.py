from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent


class BudgetAgent(BaseAgent):
    def recalculate(self, plan: dict[str, Any]) -> dict[str, Any]:
        totals = {"ticket": 0.0, "dining": 0.0, "hotel": 0.0, "transport": 0.0, "other": 0.0}

        for day in plan.get("days", []):
            for item in day.get("items", []):
                costs = item.get("costs") or {}
                for key in totals:
                    totals[key] += float(costs.get(key, 0) or 0)

        total = round(sum(totals.values()), 2)
        travelers = max(1, int(plan.get("travelers") or 1))
        plan["budget"] = {
            "ticket": round(totals["ticket"], 2),
            "dining": round(totals["dining"], 2),
            "hotel": round(totals["hotel"], 2),
            "transport": round(totals["transport"], 2),
            "other": round(totals["other"], 2),
            "total": total,
            "per_person": round(total / travelers, 2),
        }
        plan.setdefault("agent_insights", {})
        plan["agent_insights"]["budget_strategy"] = (
            "Budget updates automatically when itinerary items are edited, reordered, added, or removed."
        )
        return plan
