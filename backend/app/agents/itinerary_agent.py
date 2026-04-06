from __future__ import annotations

import json
from datetime import timedelta
from typing import Any

from app.agents.base import BaseAgent
from app.schemas import TripPlanningRequest

CITY_LIBRARY: dict[str, dict[str, Any]] = {
    "北京": {
        "overview": "这是一座把千年古都、当代城市节奏与国家级博物馆群落叠加在一起的城市，适合做主题式深度旅行。",
        "tips": [
            "热门博物馆和宫殿类景点建议至少提前 3 至 5 天预约。",
            "中轴线附近步行量较大，建议穿舒适鞋并预留安检时间。",
            "如果遇到大风天气，傍晚户外项目可替换为馆内展览。",
        ],
        "hotels": [
            {
                "name": "王府井设计感酒店",
                "address": "北京市东城区王府井大街周边",
                "price_per_night": 760,
                "reason": "适合初次到访北京，去故宫、天安门、国博都比较顺路。",
            },
            {
                "name": "亮马桥城市美学酒店",
                "address": "北京市朝阳区亮马桥商圈",
                "price_per_night": 880,
                "reason": "适合想兼顾艺术馆、夜生活与舒适住宿的用户。",
            },
            {
                "name": "前门胡同精品酒店",
                "address": "北京市西城区前门大街周边",
                "price_per_night": 690,
                "reason": "胡同氛围浓，步行就能感受到老北京街区肌理。",
            },
        ],
        "restaurants": [
            {
                "name": "四季民福烤鸭店",
                "address": "北京市东城区故宫东门附近",
                "budget": 180,
                "signature": "果木烤鸭",
                "reason": "适合安排在故宫或景山行程后，节奏自然。",
            },
            {
                "name": "方砖厂 69 号炸酱面",
                "address": "北京市东城区南锣鼓巷周边",
                "budget": 68,
                "signature": "老北京炸酱面",
                "reason": "适合中午快节奏补给，性价比高。",
            },
            {
                "name": "紫光园",
                "address": "北京市朝阳区三里屯周边",
                "budget": 96,
                "signature": "酸奶与京味热菜",
                "reason": "适合晚上作为轻松收尾餐厅。",
            },
        ],
        "spots": [
            {
                "name": "故宫博物院",
                "address": "北京市东城区景山前街 4 号",
                "description": "宫殿建筑群和皇家收藏非常完整，适合历史与建筑爱好者。",
                "ticket": 60,
                "tags": ["历史", "建筑", "博物馆"],
            },
            {
                "name": "景山公园",
                "address": "北京市西城区景山西街 44 号",
                "description": "适合俯瞰故宫中轴线，也是傍晚光线最好的位置之一。",
                "ticket": 10,
                "tags": ["观景", "城市地标"],
            },
            {
                "name": "中国国家博物馆",
                "address": "北京市东城区东长安街 16 号",
                "description": "馆藏跨度大，适合系统化了解中国历史脉络。",
                "ticket": 0,
                "tags": ["历史", "展览"],
            },
            {
                "name": "天坛公园",
                "address": "北京市东城区天坛东里甲 1 号",
                "description": "古代祭天礼制空间完整，园区适合晨间散步。",
                "ticket": 34,
                "tags": ["文化", "古建", "散步"],
            },
            {
                "name": "北海公园",
                "address": "北京市西城区文津街 1 号",
                "description": "皇家园林氛围浓，适合与什刹海片区联动。",
                "ticket": 20,
                "tags": ["园林", "轻松"],
            },
            {
                "name": "798 艺术区",
                "address": "北京市朝阳区酒仙桥路 4 号",
                "description": "工业感空间与当代艺术展并置，适合拍照和逛展。",
                "ticket": 0,
                "tags": ["艺术", "拍照"],
            },
        ],
    },
    "上海": {
        "overview": "上海适合把历史街区、现代天际线、精品餐饮和夜间景观揉合在一起，做高完成度的城市旅行。",
        "tips": [
            "外滩与陆家嘴适合安排在日落前后，视觉体验最佳。",
            "老洋房片区更适合步行探索，建议预留慢逛时间。",
            "周末热门餐厅排队较久，建议提前线上取号。",
        ],
        "hotels": [
            {
                "name": "静安摩登艺术酒店",
                "address": "上海市静安区南京西路周边",
                "price_per_night": 820,
                "reason": "吃喝逛展都方便，适合作为全城辐射点。",
            },
            {
                "name": "外滩江景酒店",
                "address": "上海市黄浦区中山东一路周边",
                "price_per_night": 980,
                "reason": "适合把夜景体验拉满，出片率高。",
            },
            {
                "name": "武康路精品酒店",
                "address": "上海市徐汇区武康路周边",
                "price_per_night": 760,
                "reason": "街区氛围好，适合喜欢建筑和咖啡文化的用户。",
            },
        ],
        "restaurants": [
            {
                "name": "成隆行蟹王府",
                "address": "上海市黄浦区九江路附近",
                "budget": 220,
                "signature": "蟹粉系列",
                "reason": "适合做一顿高完成度的本帮体验。",
            },
            {
                "name": "老吉士",
                "address": "上海市徐汇区天平路周边",
                "budget": 168,
                "signature": "本帮红烧肉",
                "reason": "餐品稳定，适合安排在街区漫游后。",
            },
            {
                "name": "光明邨大酒家",
                "address": "上海市静安区淮海中路周边",
                "budget": 88,
                "signature": "鲜肉月饼与熟食窗口",
                "reason": "适合补给型餐食，效率高。",
            },
        ],
        "spots": [
            {
                "name": "外滩",
                "address": "上海市黄浦区中山东一路",
                "description": "感受浦江两岸的经典城市天际线。",
                "ticket": 0,
                "tags": ["夜景", "地标"],
            },
            {
                "name": "上海博物馆东馆",
                "address": "上海市浦东新区世纪大道 1952 号",
                "description": "展陈完整，适合文化向用户做半天深度停留。",
                "ticket": 0,
                "tags": ["博物馆", "文化"],
            },
            {
                "name": "武康路历史文化街区",
                "address": "上海市徐汇区武康路",
                "description": "适合步行慢逛和建筑拍摄。",
                "ticket": 0,
                "tags": ["街区", "建筑"],
            },
            {
                "name": "豫园",
                "address": "上海市黄浦区福佑路 168 号",
                "description": "古典园林与老城厢商业氛围融合度高。",
                "ticket": 40,
                "tags": ["园林", "老城"],
            },
            {
                "name": "上海中心大厦观光厅",
                "address": "上海市浦东新区银城中路 501 号",
                "description": "适合作为高空视角收尾项目。",
                "ticket": 180,
                "tags": ["高空", "夜景"],
            },
            {
                "name": "西岸美术馆",
                "address": "上海市徐汇区龙腾大道 2600 号",
                "description": "适合搭配滨江步道做艺术主题行程。",
                "ticket": 100,
                "tags": ["艺术", "展览"],
            },
        ],
    },
    "杭州": {
        "overview": "杭州适合把西湖核心景观、茶文化、宋韵街区和轻松慢节奏结合起来，做一趟治愈型城市旅行。",
        "tips": [
            "西湖景区节假日人流较多，建议把人气点放在清晨或傍晚。",
            "茶山区域打车更省时，连续步行会比较耗体力。",
            "如果遇到下雨，室内博物馆和茶空间是很好的替代方案。",
        ],
        "hotels": [
            {
                "name": "湖滨观景酒店",
                "address": "杭州市上城区湖滨商圈",
                "price_per_night": 720,
                "reason": "夜游湖滨与白天西湖都方便。",
            },
            {
                "name": "满觉陇山居酒店",
                "address": "杭州市西湖区满觉陇",
                "price_per_night": 860,
                "reason": "更偏度假感，适合喜欢安静环境的用户。",
            },
            {
                "name": "武林城市设计酒店",
                "address": "杭州市拱墅区武林广场周边",
                "price_per_night": 640,
                "reason": "交通方便，预算更友好。",
            },
        ],
        "restaurants": [
            {
                "name": "楼外楼",
                "address": "杭州市西湖区孤山路 30 号",
                "budget": 168,
                "signature": "西湖醋鱼",
                "reason": "适合作为经典杭帮菜打卡点。",
            },
            {
                "name": "知味观",
                "address": "杭州市上城区仁和路 83 号",
                "budget": 68,
                "signature": "小笼与杭式点心",
                "reason": "适合做高效午餐补给。",
            },
            {
                "name": "桂语山房",
                "address": "杭州市西湖区翁家山",
                "budget": 230,
                "signature": "融合杭帮菜",
                "reason": "适合高品质收尾晚餐。",
            },
        ],
        "spots": [
            {
                "name": "西湖",
                "address": "杭州市西湖区西湖风景名胜区",
                "description": "城市与自然融合最好的核心景观，适合分时段游览。",
                "ticket": 0,
                "tags": ["自然", "地标"],
            },
            {
                "name": "灵隐飞来峰",
                "address": "杭州市西湖区法云弄 1 号",
                "description": "佛教文化氛围浓厚，兼具山林步道体验。",
                "ticket": 75,
                "tags": ["文化", "山林"],
            },
            {
                "name": "中国茶叶博物馆",
                "address": "杭州市西湖区龙井路 88 号",
                "description": "适合对茶文化和慢旅行感兴趣的用户。",
                "ticket": 0,
                "tags": ["文化", "茶"],
            },
            {
                "name": "良渚博物院",
                "address": "杭州市余杭区美丽洲路 1 号",
                "description": "适合做半天考古文明主题探索。",
                "ticket": 0,
                "tags": ["历史", "博物馆"],
            },
            {
                "name": "西溪湿地",
                "address": "杭州市西湖区天目山路 518 号",
                "description": "适合放慢节奏，切换到生态与自然主题。",
                "ticket": 80,
                "tags": ["自然", "慢游"],
            },
            {
                "name": "清河坊历史街区",
                "address": "杭州市上城区河坊街",
                "description": "适合晚上逛吃和买伴手礼。",
                "ticket": 0,
                "tags": ["街区", "美食"],
            },
        ],
    },
}

CITY_LIBRARY["广州"] = {
    "overview": "广州适合把岭南文化、城市生活感、早茶与夜间江景组合在一起，形成一套节奏流畅、吃住游都很完整的城市旅行。",
    "tips": [
        "广州天气变化快，出发前建议查看当天降雨和体感温度。",
        "老城区景点适合步行串联，珠江夜游适合安排在傍晚之后。",
        "热门早茶店建议避开周末早高峰或提前线上取号。",
    ],
    "hotels": [
        {
            "name": "珠江新城设计酒店",
            "address": "广州市天河区珠江新城商圈",
            "price_per_night": 780,
            "reason": "去广州塔、花城广场和高端商圈都很方便，适合初次到访。",
        },
        {
            "name": "北京路岭南精品酒店",
            "address": "广州市越秀区北京路步行街周边",
            "price_per_night": 620,
            "reason": "适合串联老城区、美食与历史街区。",
        },
        {
            "name": "沙面河畔美学酒店",
            "address": "广州市荔湾区沙面岛周边",
            "price_per_night": 860,
            "reason": "环境更安静，适合拍照和慢节奏旅行。",
        },
    ],
    "restaurants": [
        {
            "name": "陶陶居",
            "address": "广州市荔湾区第十甫路",
            "budget": 108,
            "signature": "虾饺、烧卖、流沙包",
            "reason": "早茶代表性强，适合把岭南味觉体验放在第一天上午。",
        },
        {
            "name": "炳胜品味",
            "address": "广州市天河区冼村路",
            "budget": 188,
            "signature": "脆皮叉烧、清蒸海鲜",
            "reason": "更适合作为正餐，能拉高整体用餐体验。",
        },
        {
            "name": "南信牛奶甜品专家",
            "address": "广州市荔湾区第十甫路",
            "budget": 36,
            "signature": "双皮奶、姜撞奶",
            "reason": "适合老城区漫游中的轻量补给。",
        },
    ],
    "spots": [
        {
            "name": "广州塔",
            "address": "广州市海珠区阅江西路 222 号",
            "description": "广州最有代表性的城市地标，适合作为夜景核心项目。",
            "ticket": 150,
            "tags": ["地标", "夜景"],
        },
        {
            "name": "陈家祠",
            "address": "广州市荔湾区中山七路恩龙里 34 号",
            "description": "岭南建筑装饰细节非常丰富，适合历史文化向用户。",
            "ticket": 10,
            "tags": ["岭南文化", "建筑"],
        },
        {
            "name": "永庆坊",
            "address": "广州市荔湾区恩宁路",
            "description": "适合步行闲逛、拍照和体验广府街区生活感。",
            "ticket": 0,
            "tags": ["街区", "在地体验"],
        },
        {
            "name": "广东省博物馆",
            "address": "广州市天河区珠江东路 2 号",
            "description": "适合搭配珠江新城与花城广场，做一条文化主题路线。",
            "ticket": 0,
            "tags": ["博物馆", "文化"],
        },
        {
            "name": "沙面",
            "address": "广州市荔湾区沙面南街",
            "description": "适合下午慢逛，建筑和树荫氛围都很出片。",
            "ticket": 0,
            "tags": ["建筑", "散步"],
        },
        {
            "name": "北京路步行街",
            "address": "广州市越秀区北京路",
            "description": "适合晚上逛吃，能够集中体验广州城市烟火气。",
            "ticket": 0,
            "tags": ["美食", "商圈"],
        },
    ],
}


class ItineraryAgent(BaseAgent):
    async def plan(
        self,
        payload: TripPlanningRequest,
        profile: dict[str, Any],
        live_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if self.qwen_client.available:
            try:
                result = await self._generate_with_qwen(payload, profile, live_context or {})
                if self._is_destination_aligned(result, payload.destination):
                    result["planner_mode"] = "qwen"
                    return result
            except Exception:
                if not self.settings.allow_demo_mode:
                    raise

        return self._build_demo_plan(payload, profile)

    async def _generate_with_qwen(
        self,
        payload: TripPlanningRequest,
        profile: dict[str, Any],
        live_context: dict[str, Any],
    ) -> dict[str, Any]:
        system_prompt = (
            "你是一名旅行设计师，要为 Web 应用生成可编辑的结构化行程。"
            "请只输出 JSON，不要输出额外说明。"
        )
        user_prompt = f"""
请为以下需求生成一个完整但可编辑的行程 JSON。字段如下：
{{
  "title": "行程标题",
  "overview": "150字内总览",
  "travel_tips": ["提示1", "提示2", "提示3"],
  "hotel_recommendations": [
    {{
      "name": "酒店名",
      "address": "地址",
      "price_per_night": 600,
      "reason": "推荐理由"
    }}
  ],
  "restaurant_recommendations": [
    {{
      "name": "餐厅名",
      "address": "地址",
      "budget": 120,
      "signature": "招牌菜",
      "reason": "推荐理由"
    }}
  ],
  "days": [
    {{
      "date": "YYYY-MM-DD",
      "theme": "当日主题",
      "summary": "当日说明",
      "items": [
        {{
          "name": "地点名",
          "category": "sight|food|hotel|activity",
          "address": "地址",
          "description": "简要说明",
          "start_time": "09:00",
          "end_time": "11:30",
          "duration_hours": 2.5,
          "costs": {{
            "ticket": 0,
            "dining": 0,
            "hotel": 0,
            "transport": 0,
            "other": 0
          }},
          "tags": ["标签1", "标签2"],
          "note": "贴士"
        }}
      ]
    }}
  ]
}}

要求：
- 每天至少给出 4 个条目，覆盖景点、餐饮、住宿。
- 景点优先顺路，结合用户偏好和预算。
- 花费给出合理估算，尽量让预算结构清晰。
- 行程语气专业、现代、有设计感，不要空泛。

用户结构化信息：
- 目的地：{payload.destination}
- 日期：{payload.start_date} 到 {payload.end_date}
- 出行人数：{payload.travelers}
- 兴趣偏好：{", ".join(payload.interests) or "综合城市体验"}
- 餐饮偏好：{", ".join(payload.food_preferences) or "无特殊限制"}
- 酒店风格：{payload.hotel_style}
- 预算档位：{payload.budget_level}
- 人均预算目标：{payload.budget_amount_per_person if payload.budget_amount_per_person is not None else "未填写"}
- 节奏：{payload.pace}
- 交通：{payload.preferred_transport}
- 备注：{payload.notes or "无"}
- 用户画像：{profile.get("travel_focus", "")}
- 兴趣偏好原文：{payload.interests_text or "无"}
- 餐饮偏好原文：{payload.food_preferences_text or "无"}
- 用户完整需求原文：{payload.user_prompt or "无"}

实时上下文：
{live_context}
"""
        return await self.qwen_client.complete_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.8,
        )

    def _build_demo_plan(self, payload: TripPlanningRequest, profile: dict[str, Any]) -> dict[str, Any]:
        city_key = self._resolve_city_key(payload.destination)
        library = CITY_LIBRARY[city_key]
        multiplier = {"economy": 0.82, "balanced": 1.0, "premium": 1.32}[payload.budget_level]
        day_count = (payload.end_date - payload.start_date).days + 1

        hotels = [
            {
                **hotel,
                "price_per_night": int(hotel["price_per_night"] * multiplier),
            }
            for hotel in library["hotels"]
        ]
        restaurants = [
            {
                **restaurant,
                "budget": int(restaurant["budget"] * multiplier),
            }
            for restaurant in library["restaurants"]
        ]

        days: list[dict[str, Any]] = []
        for day_index in range(day_count):
            date_value = payload.start_date + timedelta(days=day_index)
            morning_spot = library["spots"][(day_index * 2) % len(library["spots"])]
            afternoon_spot = library["spots"][(day_index * 2 + 1) % len(library["spots"])]
            dinner = restaurants[day_index % len(restaurants)]
            hotel = hotels[day_index % len(hotels)]

            items = [
                {
                    "name": morning_spot["name"],
                    "category": "sight",
                    "address": morning_spot["address"],
                    "description": morning_spot["description"],
                    "start_time": "09:00",
                    "end_time": "11:30",
                    "duration_hours": 2.5,
                    "costs": {
                        "ticket": int(morning_spot["ticket"] * multiplier),
                        "dining": 0,
                        "hotel": 0,
                        "transport": int(18 * multiplier),
                        "other": 0,
                    },
                    "tags": morning_spot["tags"],
                    "note": "建议出发前查看预约情况。",
                },
                {
                    "name": afternoon_spot["name"],
                    "category": "sight",
                    "address": afternoon_spot["address"],
                    "description": afternoon_spot["description"],
                    "start_time": "14:00",
                    "end_time": "17:00",
                    "duration_hours": 3.0,
                    "costs": {
                        "ticket": int(afternoon_spot["ticket"] * multiplier),
                        "dining": 0,
                        "hotel": 0,
                        "transport": int(22 * multiplier),
                        "other": 0,
                    },
                    "tags": afternoon_spot["tags"],
                    "note": "适合搭配拍照和慢逛，不必压缩得太赶。",
                },
                {
                    "name": dinner["name"],
                    "category": "food",
                    "address": dinner["address"],
                    "description": f"推荐尝试：{dinner.get('signature', '目的地特色菜')}",
                    "start_time": "18:30",
                    "end_time": "20:00",
                    "duration_hours": 1.5,
                    "costs": {
                        "ticket": 0,
                        "dining": int(dinner["budget"] * payload.travelers),
                        "hotel": 0,
                        "transport": int(15 * multiplier),
                        "other": 0,
                    },
                    "tags": ["美食", "在地体验"],
                    "note": dinner["reason"],
                },
                {
                    "name": hotel["name"],
                    "category": "hotel",
                    "address": hotel["address"],
                    "description": "作为当日休息与次日出发的基地。",
                    "start_time": "20:30",
                    "end_time": "21:00",
                    "duration_hours": 0.5,
                    "costs": {
                        "ticket": 0,
                        "dining": 0,
                        "hotel": int(hotel["price_per_night"]),
                        "transport": 0,
                        "other": 0,
                    },
                    "tags": ["住宿", payload.hotel_style or "舒适"],
                    "note": hotel["reason"],
                },
            ]

            days.append(
                {
                    "date": date_value.isoformat(),
                    "theme": f"第 {day_index + 1} 天 · {morning_spot['tags'][0]}与{afternoon_spot['tags'][0]}主题",
                    "summary": f"围绕{morning_spot['name']}和{afternoon_spot['name']}展开，晚上用一顿稳定的在地餐食和舒适住宿收尾。",
                    "items": items,
                }
            )

        return {
            "planner_mode": "demo",
            "title": f"{payload.destination}{day_count}天智能旅行方案",
            "overview": f"{library['overview']} 本次方案重点围绕“{profile.get('travel_focus', payload.destination)}”来安排，确保每天都有清晰主题和可执行节奏。",
            "travel_tips": library["tips"],
            "hotel_recommendations": hotels,
            "restaurant_recommendations": restaurants,
            "days": days,
        }

    def _resolve_city_key(self, destination: str) -> str:
        for key in CITY_LIBRARY:
            if key in destination:
                return key
        return "北京"

    def _is_destination_aligned(self, result: dict[str, Any], destination: str) -> bool:
        requested_city = self._resolve_city_key(destination)
        serialized = json.dumps(result, ensure_ascii=False)

        if requested_city in serialized:
            return True

        # If the model mentions another known city while missing the requested one,
        # treat it as a drift and fall back to deterministic city data.
        for city in CITY_LIBRARY:
            if city != requested_city and city in serialized:
                return False

        items = []
        for day in result.get("days") or []:
            items.extend(day.get("items") or [])

        addresses = " ".join(str(item.get("address") or "") for item in items)
        if requested_city and requested_city in addresses:
            return True

        return False
