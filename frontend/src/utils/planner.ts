import type {
  Coordinate,
  DayPlan,
  MapPoint,
  RouteSegment,
  TripBudget,
  TripItem,
  TripPlan,
  TripRecord,
} from '../types'

const DAY_COLORS = ['#ff8a00', '#2dd4bf', '#60a5fa', '#f472b6', '#facc15']

function numberValue(value: unknown) {
  return Number.isFinite(Number(value)) ? Number(value) : 0
}

function centerOf(points: Coordinate[]) {
  if (!points.length) return null
  const total = points.reduce(
    (acc, point) => {
      acc.lat += point.lat
      acc.lng += point.lng
      return acc
    },
    { lat: 0, lng: 0 },
  )
  return {
    lat: total.lat / points.length,
    lng: total.lng / points.length,
  }
}

function distanceBetween(a: Coordinate, b: Coordinate) {
  const toRad = (value: number) => (value * Math.PI) / 180
  const radius = 6371
  const dLat = toRad(b.lat - a.lat)
  const dLng = toRad(b.lng - a.lng)
  const area =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(a.lat)) * Math.cos(toRad(b.lat)) * Math.sin(dLng / 2) ** 2
  return radius * 2 * Math.atan2(Math.sqrt(area), Math.sqrt(1 - area))
}

export function formatCurrency(value: number) {
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY',
    maximumFractionDigits: 0,
  }).format(numberValue(value))
}

export function formatDateLabel(value: string) {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat('zh-CN', {
    month: 'short',
    day: 'numeric',
    weekday: 'short',
  }).format(date)
}

export function calculateBudget(plan: TripPlan): TripBudget {
  const budget = plan.days.reduce(
    (acc, day) => {
      day.items.forEach((item) => {
        acc.ticket += numberValue(item.costs.ticket)
        acc.dining += numberValue(item.costs.dining)
        acc.hotel += numberValue(item.costs.hotel)
        acc.transport += numberValue(item.costs.transport)
        acc.other += numberValue(item.costs.other)
      })
      return acc
    },
    { ticket: 0, dining: 0, hotel: 0, transport: 0, other: 0 },
  )
  const total = budget.ticket + budget.dining + budget.hotel + budget.transport + budget.other
  const travelers = Math.max(1, plan.travelers || 1)
  return {
    ...budget,
    total,
    per_person: total / travelers,
  }
}

function buildLocalSegments(items: TripItem[]): RouteSegment[] {
  const points = items.filter((item): item is TripItem & { coordinate: Coordinate } => Boolean(item.coordinate))
  return points.slice(0, -1).map((item, index) => {
    const next = points[index + 1]
    const distance = distanceBetween(item.coordinate, next.coordinate)
    return {
      from_name: item.name,
      to_name: next.name,
      mode: distance <= 2 ? '步行' : '驾车',
      distance_km: Number(distance.toFixed(1)),
      duration_minutes: Math.max(5, Math.round((distance / (distance <= 2 ? 4.5 : 25)) * 60)),
      summary: '基于当前编辑内容生成的前端预览路线。',
      polyline: [item.coordinate, next.coordinate],
    }
  })
}

function syncDayRoute(day: DayPlan) {
  const coordinates = day.items
    .map((item) => item.coordinate)
    .filter((point): point is Coordinate => Boolean(point))
  const fallbackSegments = buildLocalSegments(day.items)
  const polyline = fallbackSegments.flatMap((segment) => segment.polyline)
  return {
    ...day,
    route: {
      center: centerOf(coordinates),
      segments: fallbackSegments,
      polyline: polyline.length ? polyline : coordinates,
    },
  }
}

export function buildMapPoints(plan: TripPlan): MapPoint[] {
  return plan.days.flatMap((day, dayIndex) =>
    day.items.flatMap((item, itemIndex) =>
      item.coordinate
        ? [
            {
              id: item.id || `d${dayIndex + 1}-${itemIndex + 1}`,
              name: item.name,
              category: item.category,
              day_index: dayIndex,
              label: `D${dayIndex + 1}-${itemIndex + 1}`,
              coordinate: item.coordinate,
            },
          ]
        : [],
    ),
  )
}

export function syncDerivedPlanState(plan: TripPlan): TripPlan {
  const cloned = structuredClone(plan) as TripPlan
  cloned.days = cloned.days.map(syncDayRoute)
  cloned.map_points = buildMapPoints(cloned)
  cloned.budget = calculateBudget(cloned)
  return cloned
}

export function normalizeTripRecord(record: TripRecord): TripRecord {
  return {
    ...record,
    plan: syncDerivedPlanState(record.plan),
  }
}

export function createEmptyItem(dayIndex: number, itemIndex: number): TripItem {
  const timeSlots = ['09:00', '12:00', '14:00', '17:00', '20:00']
  return {
    id: `d${dayIndex + 1}-${itemIndex + 1}-${Date.now()}`,
    name: '新增行程点',
    category: 'activity',
    address: '',
    description: '你可以在这里填写新的景点、餐厅或交通安排。',
    start_time: timeSlots[Math.min(itemIndex, timeSlots.length - 1)],
    end_time: '21:00',
    duration_hours: 1,
    costs: {
      ticket: 0,
      dining: 0,
      hotel: 0,
      transport: 0,
      other: 0,
    },
    tags: [],
    note: '',
    image_url: '',
    coordinate: null,
  }
}

export function dayColor(index: number) {
  return DAY_COLORS[index % DAY_COLORS.length]
}

export function slugify(value: string) {
  return value
    .trim()
    .toLowerCase()
    .replace(/[^\w\u4e00-\u9fa5-]+/g, '-')
    .replace(/-+/g, '-')
}
