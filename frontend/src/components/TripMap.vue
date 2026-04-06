<template>
  <div class="trip-map">
    <div ref="mapRef" class="trip-map__canvas"></div>

    <div class="trip-map__toolbar">
      <span class="trip-map__badge" :class="{ 'is-fallback': !hasAmapKey }">
        {{ hasAmapKey ? '高德真实地图' : '地图配置缺失' }}
      </span>

      <button
        v-if="hasAmapKey"
        class="trip-map__toggle"
        type="button"
        @click="trafficVisible = !trafficVisible"
      >
        {{ trafficVisible ? '实时路况：开' : '实时路况：关' }}
      </button>
    </div>

    <div v-if="overlayMessage" class="trip-map__empty">
      <div class="trip-map__empty-card">
        <strong>{{ overlayTitle }}</strong>
        <p>{{ overlayMessage }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'

import { hasAmapConfig, loadAmap } from '../lib/amap'
import type { Coordinate, TripItem, TripPlan } from '../types'
import { dayColor } from '../utils/planner'

const props = defineProps<{
  plan: TripPlan | null
  activeDay: number
}>()

const DEFAULT_CENTER: [number, number] = [116.397428, 39.90923]

const mapRef = ref<HTMLDivElement | null>(null)
const loadingMap = ref(false)
const mapError = ref('')
const trafficVisible = ref(true)
const hasAmapKey = hasAmapConfig()

let map: any = null
let trafficLayer: any = null
let infoWindow: any = null
let overlays: any[] = []

const overlayTitle = computed(() => {
  if (!hasAmapKey) return '还没有接入高德地图'
  if (loadingMap.value) return '高德地图加载中'
  if (mapError.value) return '高德地图加载失败'
  if (!props.plan) return '等待生成行程'
  return ''
})

const overlayMessage = computed(() => {
  if (!hasAmapKey) {
    return '请在 frontend/.env 中配置 VITE_AMAP_JS_KEY 和 VITE_AMAP_SECURITY_CODE，然后重启前端。'
  }
  if (loadingMap.value) {
    return '正在连接高德 JavaScript API 2.0，并初始化真实地图。'
  }
  if (mapError.value) {
    return mapError.value
  }
  if (!props.plan) {
    return '生成行程后，这里会展示真实地图、站点分布和路线顺序。'
  }
  return ''
})

function toLngLat(coordinate: Coordinate) {
  return [coordinate.lng, coordinate.lat]
}

function createMarkerContent(label: string, color: string, active: boolean) {
  const node = document.createElement('div')
  node.className = `trip-map-marker${active ? '' : ' is-muted'}`
  node.style.setProperty('--marker-color', color)
  node.innerHTML = `<span>${label}</span>`
  return node
}

function createInfoContent(item: TripItem, dayTheme: string, label: string) {
  const costs = item.costs || {
    ticket: 0,
    dining: 0,
    hotel: 0,
    transport: 0,
    other: 0,
  }

  return `
    <div class="trip-map-info">
      <div class="trip-map-info__label">${label}</div>
      <h4>${item.name}</h4>
      <p>${dayTheme}</p>
      <p>${item.start_time} - ${item.end_time}</p>
      <p>${item.address || '地址待补充'}</p>
      <p>${item.description || '支持编辑后重新保存。'}</p>
      <p>预算：门票 ${costs.ticket} / 餐饮 ${costs.dining} / 住宿 ${costs.hotel} / 交通 ${costs.transport}</p>
    </div>
  `
}

function clearOverlays() {
  overlays.forEach((overlay) => overlay?.setMap?.(null))
  overlays = []
}

function pathFromDay(day: TripPlan['days'][number]) {
  const routePath = day.route?.polyline?.length
    ? day.route.polyline
    : day.items
        .map((item) => item.coordinate)
        .filter((point): point is Coordinate => Boolean(point))

  return routePath.map(toLngLat)
}

function syncTrafficLayer() {
  if (!trafficLayer) return
  trafficLayer.setMap(trafficVisible.value ? map : null)
}

function draw() {
  if (!map || !window.AMap) return

  clearOverlays()

  if (!props.plan) {
    map.setZoomAndCenter(5, DEFAULT_CENTER)
    return
  }

  const AMap = window.AMap
  const fitTargets: any[] = []
  const allTargets: any[] = []

  props.plan.days.forEach((day, dayIndex) => {
    const color = dayColor(dayIndex)
    const active = props.activeDay === dayIndex
    const path = pathFromDay(day)

    if (path.length > 1) {
      const polyline = new AMap.Polyline({
        path,
        strokeColor: color,
        strokeWeight: active ? 6 : 4,
        strokeOpacity: active ? 0.96 : 0.28,
        strokeStyle: active ? 'solid' : 'dashed',
        lineJoin: 'round',
        lineCap: 'round',
        showDir: active,
      })
      polyline.setMap(map)
      overlays.push(polyline)
      allTargets.push(polyline)
      if (active) fitTargets.push(polyline)
    }

    day.items.forEach((item, itemIndex) => {
      if (!item.coordinate) return

      const label = `D${dayIndex + 1}-${itemIndex + 1}`
      const marker = new AMap.Marker({
        position: toLngLat(item.coordinate),
        anchor: 'center',
        offset: new AMap.Pixel(0, 0),
        content: createMarkerContent(label, color, active),
        zIndex: active ? 220 : 120,
      })

      marker.on('click', () => {
        infoWindow?.setContent(createInfoContent(item, day.theme, label))
        infoWindow?.open(map, marker.getPosition())
      })

      marker.setMap(map)
      overlays.push(marker)
      allTargets.push(marker)
      if (active) fitTargets.push(marker)
    })
  })

  const targets = fitTargets.length ? fitTargets : allTargets
  if (targets.length) {
    map.setFitView(targets, false, [50, 50, 50, 50], 15)
  } else {
    map.setZoomAndCenter(5, DEFAULT_CENTER)
  }
}

async function initMap() {
  if (!mapRef.value || !hasAmapKey || map) return

  loadingMap.value = true
  mapError.value = ''

  try {
    const AMap = await loadAmap()
    map = new AMap.Map(mapRef.value, {
      zoom: 11,
      center: DEFAULT_CENTER,
      resizeEnable: true,
      mapStyle: import.meta.env.VITE_AMAP_MAP_STYLE || 'amap://styles/normal',
      viewMode: '2D',
      features: ['bg', 'road', 'building', 'point'],
    })

    infoWindow = new AMap.InfoWindow({
      isCustom: false,
      offset: new AMap.Pixel(0, -18),
    })

    trafficLayer = new AMap.TileLayer.Traffic({
      zIndex: 12,
      autoRefresh: true,
      interval: 180,
    })

    map.addControl(new AMap.Scale())
    map.addControl(new AMap.ToolBar())
    syncTrafficLayer()
    draw()
  } catch (error) {
    console.error(error)
    mapError.value = '高德地图脚本加载失败，请检查 Key、SecurityCode 或网络环境。'
  } finally {
    loadingMap.value = false
  }
}

onMounted(async () => {
  await initMap()
})

onBeforeUnmount(() => {
  clearOverlays()
  trafficLayer?.setMap?.(null)
  map?.destroy?.()
  map = null
})

watch(
  () => [props.plan, props.activeDay],
  () => draw(),
  { deep: true },
)

watch(trafficVisible, () => {
  syncTrafficLayer()
})
</script>

<style scoped>
.trip-map {
  position: relative;
  min-height: 420px;
  overflow: hidden;
}

.trip-map__canvas {
  min-height: 420px;
  border-radius: 24px;
  overflow: hidden;
  background: linear-gradient(160deg, #f8fafc, #e2e8f0);
}

.trip-map__toolbar {
  position: absolute;
  top: 1rem;
  right: 1rem;
  z-index: 20;
  display: flex;
  gap: 0.6rem;
}

.trip-map__badge,
.trip-map__toggle {
  border-radius: 999px;
  padding: 0.65rem 0.9rem;
  border: 1px solid rgba(226, 232, 240, 1);
  background: rgba(255, 255, 255, 0.94);
  color: #0f172a;
  font-size: 0.84rem;
  backdrop-filter: blur(10px);
}

.trip-map__badge.is-fallback {
  background: rgba(255, 237, 213, 0.95);
  color: #9a3412;
  border-color: rgba(254, 215, 170, 1);
}

.trip-map__toggle {
  cursor: pointer;
}

.trip-map__empty {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  padding: 1.5rem;
  pointer-events: none;
}

.trip-map__empty-card {
  max-width: 32rem;
  border-radius: 24px;
  padding: 1.1rem 1.2rem;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(226, 232, 240, 0.95);
  color: #334155;
  text-align: center;
}

.trip-map__empty-card strong {
  display: block;
  margin-bottom: 0.55rem;
  color: #0f172a;
}

:deep(.trip-map-marker) {
  width: 2.4rem;
  height: 2.4rem;
  display: grid;
  place-items: center;
  border-radius: 999px;
  background: var(--marker-color);
  color: #fff;
  font-weight: 700;
  font-size: 0.78rem;
  box-shadow:
    0 8px 24px rgba(15, 23, 42, 0.14),
    0 0 0 4px rgba(255, 255, 255, 0.88);
  transform: translate(-50%, -50%);
}

:deep(.trip-map-marker.is-muted) {
  opacity: 0.7;
}

:deep(.trip-map-info) {
  max-width: 18rem;
  line-height: 1.6;
  color: #0f172a;
}

:deep(.trip-map-info__label) {
  display: inline-flex;
  border-radius: 999px;
  padding: 0.16rem 0.5rem;
  margin-bottom: 0.4rem;
  background: rgba(59, 130, 246, 0.12);
  color: #1d4ed8;
  font-size: 0.78rem;
  font-weight: 700;
}

:deep(.trip-map-info h4) {
  margin: 0 0 0.35rem;
  font-size: 1rem;
}

:deep(.trip-map-info p) {
  margin: 0.2rem 0;
}
</style>
