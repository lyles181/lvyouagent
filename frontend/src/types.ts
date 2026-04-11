export type BudgetLevel = 'economy' | 'balanced' | 'premium'
export type TransportMode = 'walking' | 'public' | 'taxi' | 'mixed'
export type TripItemCategory = 'sight' | 'food' | 'hotel' | 'activity' | 'transport'

export interface Coordinate {
  lat: number
  lng: number
}

export interface CostBreakdown {
  ticket: number
  dining: number
  hotel: number
  transport: number
  other: number
}

export interface TripItem {
  id: string
  name: string
  category: TripItemCategory | string
  address: string
  description: string
  start_time: string
  end_time: string
  duration_hours: number
  costs: CostBreakdown
  tags: string[]
  note: string
  image_url?: string
  coordinate?: Coordinate | null
}

export interface RouteSegment {
  from_name: string
  to_name: string
  mode: string
  distance_km: number
  duration_minutes: number
  summary: string
  polyline: Coordinate[]
}

export interface DayRoute {
  center?: Coordinate | null
  segments: RouteSegment[]
  polyline: Coordinate[]
}

export interface DayPlan {
  date: string
  theme: string
  summary: string
  items: TripItem[]
  route: DayRoute
}

export interface HotelRecommendation {
  name: string
  address: string
  price_per_night: number
  reason: string
}

export interface RestaurantRecommendation {
  name: string
  address: string
  budget: number
  signature: string
  reason: string
}

export interface MapPoint {
  id: string
  name: string
  category: string
  day_index: number
  label: string
  coordinate: Coordinate
}

export interface TripBudget extends CostBreakdown {
  total: number
  per_person: number
}

export interface AgentInsights {
  preference_summary: string
  routing_summary: string
  budget_strategy: string
}

export interface TripPlan {
  planner_mode: string
  title: string
  destination: string
  start_date: string
  end_date: string
  travelers: number
  budget_level: BudgetLevel | string
  budget_amount_per_person?: number | null
  preferred_transport: TransportMode | string
  pace: string
  interests: string[]
  interests_text?: string
  food_preferences: string[]
  food_preferences_text?: string
  hotel_style: string
  notes: string
  user_prompt?: string
  overview: string
  travel_tips: string[]
  hotel_recommendations: HotelRecommendation[]
  restaurant_recommendations: RestaurantRecommendation[]
  days: DayPlan[]
  map_points: MapPoint[]
  budget: TripBudget
  agent_insights: AgentInsights
}

export interface TripRecord {
  id: number
  title: string
  destination: string
  start_date: string
  end_date: string
  created_at: string
  updated_at: string
  plan: TripPlan
}

export interface TripListItem {
  id: number
  title: string
  destination: string
  start_date: string
  end_date: string
  created_at: string
  updated_at: string
  budget_total: number
  planner_mode: string
}

export interface User {
  id: number
  username: string
  email: string
  created_at: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export interface PlanningFormPayload {
  destination: string
  start_date: string
  end_date: string
  travelers: number
  budget_level: BudgetLevel
  budget_amount_per_person: number | null
  interests: string[]
  interests_text: string
  preferred_transport: TransportMode
  food_preferences: string[]
  food_preferences_text: string
  hotel_style: string
  pace: 'relaxed' | 'balanced' | 'intensive'
  notes: string
  user_prompt: string
}

export interface IntegrationSettings {
  active_model_provider: 'qwen' | 'openai'
  active_model_label: string
  dashscope_api_key_masked: string
  dashscope_configured: boolean
  dashscope_base_url: string
  dashscope_model: string
  openai_api_key_masked: string
  openai_configured: boolean
  openai_base_url: string
  openai_model: string
  amap_web_key_masked: string
  amap_configured: boolean
  live_data_enabled: boolean
  updated_at: string | null
}

export interface IntegrationSettingsUpdate {
  active_model_provider?: 'qwen' | 'openai'
  dashscope_api_key?: string
  dashscope_base_url?: string
  dashscope_model?: string
  openai_api_key?: string
  openai_base_url?: string
  openai_model?: string
  amap_web_key?: string
}

export interface IntegrationTestResponse {
  active_model_provider: 'qwen' | 'openai'
  active_model_connected: boolean
  active_model_message: string
  dashscope_connected: boolean
  dashscope_message: string
  openai_connected: boolean
  openai_message: string
  amap_configured: boolean
  live_data_enabled: boolean
}
