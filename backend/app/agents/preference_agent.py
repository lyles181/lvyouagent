from __future__ import annotations

from typing import Any

from app.agents.base import BaseAgent
from app.schemas import TripPlanningRequest


class PreferenceAgent(BaseAgent):
    async def analyze(
        self,
        payload: TripPlanningRequest,
        live_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if self.qwen_client.available:
            try:
                return await self._generate_with_qwen(payload, live_context or {})
            except Exception:
                if not self.settings.allow_demo_mode:
                    raise

        return self._fallback_profile(payload)

    async def _generate_with_qwen(
        self,
        payload: TripPlanningRequest,
        live_context: dict[str, Any],
    ) -> dict[str, Any]:
        system_prompt = (
            "你是一名专业旅行偏好分析顾问。"
            "你要分析用户的原始文字输入，提炼真实偏好、预算策略和旅行重点。"
            "只输出 JSON，不要输出解释。"
        )
        user_prompt = f"""
请根据以下旅行需求，输出 JSON：
{{
  "persona_title": "一句话概括用户旅行风格",
  "travel_focus": "100字内总结旅行重点",
  "experience_goals": ["目标1", "目标2", "目标3"],
  "cost_strategy": "预算分配建议",
  "must_have_tags": ["标签1", "标签2", "标签3"],
  "vibe_keywords": ["关键词1", "关键词2", "关键词3"]
}}

用户结构化信息：
- 目的地：{payload.destination}
- 出行日期：{payload.start_date} 到 {payload.end_date}
- 出行人数：{payload.travelers}
- 预算档位：{payload.budget_level}
- 人均预算目标：{payload.budget_amount_per_person if payload.budget_amount_per_person is not None else "未填写"}
- 交通偏好：{payload.preferred_transport}
- 酒店风格：{payload.hotel_style}
- 行程节奏：{payload.pace}

用户原始文字输入：
- 兴趣偏好原文：{payload.interests_text or ", ".join(payload.interests) or "无"}
- 餐饮偏好原文：{payload.food_preferences_text or ", ".join(payload.food_preferences) or "无"}
- 补充说明原文：{payload.notes or "无"}
- 全量需求原文：{payload.user_prompt or "无"}

实时上下文：
{live_context}
"""
        return await self.qwen_client.complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.4,
        )

    def _fallback_profile(self, payload: TripPlanningRequest) -> dict[str, Any]:
        interest_text = (
            payload.interests_text
            or "、".join(payload.interests[:3])
            or "城市地标与在地体验"
        )
        pace_map = {
            "relaxed": "轻松慢游",
            "balanced": "张弛有度",
            "intensive": "高密度探索",
        }
        budget_map = {
            "economy": "优先控制核心花费，把预算集中在高性价比景点和餐饮上",
            "balanced": "维持体验与预算平衡，兼顾经典景点、特色餐饮与舒适住宿",
            "premium": "优先保证体验品质，在酒店、特色餐厅和深度体验上适度加码",
        }
        extra_budget_note = (
            f" 目标人均预算约为 {payload.budget_amount_per_person:.0f} 元。"
            if payload.budget_amount_per_person is not None
            else ""
        )
        return {
            "persona_title": f"{pace_map.get(payload.pace, '张弛有度')}的{payload.destination}探索者",
            "travel_focus": f"本次旅程以{interest_text}为核心，兼顾路线顺畅、预算清晰和体验完整。{extra_budget_note}",
            "experience_goals": [
                "每天有明确主题，避免在多个平台反复查资料",
                "景点、餐饮、酒店形成顺路组合，减少折返",
                "在预算可控前提下保留目的地代表性体验",
            ],
            "cost_strategy": budget_map.get(payload.budget_level, budget_map["balanced"]),
            "must_have_tags": payload.interests[:4] or ["地标", "美食", "步行友好"],
            "vibe_keywords": [payload.destination, payload.pace, payload.budget_level],
        }
