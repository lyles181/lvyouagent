<template>
  <div class="workspace">
    <aside class="panel workspace-sidebar" :class="{ 'is-collapsed': sidebarCollapsed }">
      <div class="workspace-sidebar__top">
        <button class="nav-icon nav-icon--back" type="button" @click="goDashboard">
          <ArrowLeft :size="16" />
          <span v-if="!sidebarCollapsed">返回</span>
        </button>

        <button class="nav-icon nav-icon--collapse" type="button" @click="toggleSidebar">
          <PanelLeftClose v-if="!sidebarCollapsed" :size="16" />
          <PanelLeftOpen v-else :size="16" />
        </button>
      </div>

      <div class="workspace-nav">
        <button
          v-for="item in sections"
          :key="item.key"
          class="nav-icon"
          :class="{ active: activeSection === item.key }"
          type="button"
          @click="activeSection = item.key"
        >
          <component :is="item.icon" :size="16" />
          <span v-if="!sidebarCollapsed">{{ item.label }}</span>
        </button>
      </div>

      <div v-if="currentPlan" class="workspace-daynav">
        <button
          v-for="(day, index) in currentPlan.days"
          :key="day.date"
          class="nav-day"
          :class="{ active: selectedDay === index }"
          type="button"
          @click="selectDay(index)"
        >
          <span>D{{ index + 1 }}</span>
          <small v-if="!sidebarCollapsed">{{ formatDateLabel(day.date) }}</small>
        </button>
      </div>
    </aside>

    <main class="workspace-main">
      <section class="panel workspace-header">
        <div v-if="currentPlan" class="stack">
          <span class="status-pill status-pill--active-provider">{{ plannerModeLabel(currentPlan.planner_mode) }}</span>
          <span class="status-pill">{{ currentPlan.planner_mode === 'qwen' ? 'Qwen 行程工作台' : 'Demo 行程工作台' }}</span>
          <h1>{{ currentPlan.title }}</h1>
          <p class="muted">{{ currentPlan.overview }}</p>
        </div>

        <div class="workspace-actions">
          <button class="btn btn-secondary" type="button" :disabled="saving || !currentPlan" @click="saveTrip">
            <Save :size="16" />
            {{ saving ? '保存中...' : '保存方案' }}
          </button>
          <button class="btn btn-ghost" type="button" :disabled="exportLoading || !currentPlan" @click="exportAsImage">
            <Download :size="16" />
            导出图片
          </button>
          <button class="btn btn-ghost" type="button" :disabled="exportLoading || !currentPlan" @click="exportAsPdf">
            <FileDown :size="16" />
            导出 PDF
          </button>
          <button class="btn btn-ghost danger-text" type="button" :disabled="!currentTrip" @click="deleteCurrentTrip">
            <Trash2 :size="16" />
            删除
          </button>
        </div>
      </section>

      <p v-if="feedback" class="feedback-line">{{ feedback }}</p>
      <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

      <section v-if="!currentPlan" class="panel empty-state">
        <p>没有找到对应行程，请返回控制台重新生成或从历史方案进入。</p>
      </section>

      <section v-else ref="exportTarget" class="stack">
        <article v-if="activeSection === 'overview'" class="panel stack">
          <div class="section-header">
            <div>
              <h3>方案总览</h3>
              <p class="muted small-text">只显示摘要和关键建议，不显示长表单。</p>
            </div>
          </div>

          <div class="summary-cards summary-cards--three">
            <article class="summary-card">
              <span>目的地</span>
              <strong>{{ currentPlan.destination }}</strong>
            </article>
            <article class="summary-card">
              <span>站点数量</span>
              <strong>{{ totalStops }}</strong>
            </article>
            <article class="summary-card">
              <span>总预算</span>
              <strong>{{ formatCurrency(currentPlan.budget.total) }}</strong>
            </article>
          </div>

          <div class="summary-cards summary-cards--three">
            <article class="summary-card">
              <span>偏好总结</span>
              <p>{{ currentPlan.agent_insights.preference_summary }}</p>
            </article>
            <article class="summary-card">
              <span>路线摘要</span>
              <p>{{ currentPlan.agent_insights.routing_summary }}</p>
            </article>
            <article class="summary-card">
              <span>预算策略</span>
              <p>{{ currentPlan.agent_insights.budget_strategy }}</p>
            </article>
          </div>
        </article>

        <article v-if="activeSection === 'map'" class="panel stack">
          <div class="section-header">
            <div>
              <h3>地图可视化</h3>
              <p class="muted small-text">通过左侧天数按钮切换不同日期的路线。</p>
            </div>
          </div>
          <TripMap :plan="currentPlan" :active-day="selectedDay" />
        </article>

        <article v-if="activeSection === 'budget'" class="panel stack">
          <div class="section-header">
            <div>
              <h3>预算计算</h3>
              <p class="muted small-text">预算目标与实际花费会在这里并排展示。</p>
            </div>
          </div>

          <div class="summary-cards summary-cards--three">
            <article class="summary-card">
              <span>总预算</span>
              <strong>{{ formatCurrency(currentPlan.budget.total) }}</strong>
            </article>
            <article class="summary-card">
              <span>实际人均预算</span>
              <strong>{{ formatCurrency(currentPlan.budget.per_person) }}</strong>
            </article>
            <article class="summary-card">
              <span>人均预算目标</span>
              <strong>{{ currentPlan.budget_amount_per_person != null ? formatCurrency(currentPlan.budget_amount_per_person) : '未设置' }}</strong>
            </article>
          </div>

          <div v-if="budgetDeltaText" class="summary-card summary-card--highlight">
            <span>预算差额</span>
            <strong>{{ budgetDeltaText }}</strong>
            <p class="muted">正数表示超支，负数表示低于目标。</p>
          </div>

          <BudgetChart :budget="currentPlan.budget" />
        </article>

        <article v-if="activeSection === 'editor' && currentDay" class="panel day-editor-panel">
          <div class="editor-header">
            <div>
              <h3>{{ currentDay.theme }}</h3>
              <p class="muted small-text">{{ formatDateLabel(currentDay.date) }}</p>
            </div>
            <button class="btn btn-secondary" type="button" @click="addItem">
              <Plus :size="16" />
              添加地点
            </button>
          </div>

          <label class="field">
            <span>当日概述</span>
            <textarea v-model="currentDay.summary" rows="3" @input="refreshLocalTrip"></textarea>
          </label>

          <div v-if="currentDay.route.segments.length" class="route-strip">
            <span v-for="segment in currentDay.route.segments" :key="`${segment.from_name}-${segment.to_name}`">
              {{ segment.from_name }} → {{ segment.to_name }} · {{ segment.mode }} · {{ segment.distance_km }}km
            </span>
          </div>

          <div class="item-cards">
            <article v-for="(item, itemIndex) in currentDay.items" :key="item.id" class="spot-card">
              <div class="spot-card__media">
                <img
                  v-if="resolvedImage(item)"
                  :src="resolvedImage(item)!"
                  :alt="item.name"
                  class="spot-card__image"
                />
                <div v-else class="spot-card__placeholder">
                  <span>未找到实景照片</span>
                </div>
              </div>

              <div class="spot-card__body">
                <div class="spot-card__top">
                  <div class="spot-card__title">
                    <input v-model.trim="item.name" type="text" @input="refreshLocalTrip" />
                    <select v-model="item.category" @change="refreshLocalTrip">
                      <option value="sight">景点</option>
                      <option value="food">餐饮</option>
                      <option value="hotel">住宿</option>
                      <option value="activity">活动</option>
                      <option value="transport">交通</option>
                    </select>
                  </div>

                  <div class="mini-actions">
                    <button class="icon-circle" type="button" @click="moveItem(itemIndex, -1)">
                      <ChevronUp :size="14" />
                    </button>
                    <button class="icon-circle" type="button" @click="moveItem(itemIndex, 1)">
                      <ChevronDown :size="14" />
                    </button>
                    <button class="icon-circle danger" type="button" @click="removeItem(item.id)">
                      <Trash2 :size="14" />
                    </button>
                  </div>
                </div>

                <div class="compact-grid">
                  <label class="field">
                    <span>开始</span>
                    <input v-model="item.start_time" type="time" @input="refreshLocalTrip" />
                  </label>
                  <label class="field">
                    <span>结束</span>
                    <input v-model="item.end_time" type="time" @input="refreshLocalTrip" />
                  </label>
                  <label class="field">
                    <span>时长</span>
                    <input
                      v-model.number="item.duration_hours"
                      type="number"
                      min="0"
                      step="0.5"
                      @input="refreshLocalTrip"
                    />
                  </label>
                </div>

                <label class="field">
                  <span>地址</span>
                  <input v-model.trim="item.address" type="text" @input="refreshLocalTrip" />
                </label>

                <label class="field">
                  <span>图片链接</span>
                  <input
                    v-model.trim="item.image_url"
                    type="text"
                    placeholder="可手动填写景点图片 URL"
                    @input="refreshLocalTrip"
                  />
                </label>

                <label class="field">
                  <span>描述</span>
                  <textarea v-model="item.description" rows="3" @input="refreshLocalTrip"></textarea>
                </label>

                <label class="field">
                  <span>标签</span>
                  <input :value="item.tags.join(', ')" type="text" @change="onTagChange(itemIndex, $event)" />
                </label>

                <label class="field">
                  <span>备注</span>
                  <textarea v-model="item.note" rows="2" @input="refreshLocalTrip"></textarea>
                </label>

                <div class="cost-chips">
                  <span v-for="cost in visibleCosts(item.costs)" :key="cost.key" class="cost-chip">
                    {{ cost.label }} {{ formatCurrency(cost.value) }}
                  </span>
                  <span v-if="visibleCosts(item.costs).length === 0" class="cost-chip cost-chip--free">免费</span>
                </div>
              </div>
            </article>
          </div>
        </article>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import {
  ArrowLeft,
  ChevronDown,
  ChevronUp,
  Download,
  FileDown,
  Layers3,
  Map,
  PanelLeftClose,
  PanelLeftOpen,
  PiggyBank,
  Plus,
  Save,
  ScrollText,
  Trash2,
} from 'lucide-vue-next'
import { computed, defineAsyncComponent, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

import TripMap from '../components/TripMap.vue'
import { useTripStore } from '../stores/trips'
import type { CostBreakdown, TripItem } from '../types'
import { getApiErrorMessage } from '../utils/http'
import { createEmptyItem, formatCurrency, formatDateLabel, slugify } from '../utils/planner'

const SIDEBAR_KEY = 'trip_plan_workspace_sidebar_collapsed'

const BudgetChart = defineAsyncComponent(() => import('../components/BudgetChart.vue'))

const route = useRoute()
const router = useRouter()
const tripStore = useTripStore()

const activeSection = ref<'overview' | 'map' | 'budget' | 'editor'>('overview')
const selectedDay = ref(0)
const saving = ref(false)
const exportLoading = ref(false)
const feedback = ref('')
const errorMessage = ref('')
const exportTarget = ref<HTMLElement | null>(null)
const sidebarCollapsed = ref(false)

const sections = [
  { key: 'overview', label: '总览', icon: Layers3 },
  { key: 'map', label: '地图', icon: Map },
  { key: 'budget', label: '预算', icon: PiggyBank },
  { key: 'editor', label: '编辑', icon: ScrollText },
] as const

const currentTrip = computed(() => tripStore.currentTrip)
const currentPlan = computed(() => currentTrip.value?.plan ?? null)
const currentDay = computed(() => currentPlan.value?.days[selectedDay.value] ?? null)
function plannerModeLabel(mode: string) {
  if (mode === 'qwen') return 'Qwen 工作台'
  if (mode === 'openai') return 'OpenAI 工作台'
  return 'Demo 工作台'
}
const totalStops = computed(() =>
  currentPlan.value ? currentPlan.value.days.reduce((sum, day) => sum + day.items.length, 0) : 0,
)
const budgetDelta = computed(() => {
  if (!currentPlan.value?.budget_amount_per_person && currentPlan.value?.budget_amount_per_person !== 0) {
    return null
  }
  return currentPlan.value.budget.per_person - Number(currentPlan.value.budget_amount_per_person)
})
const budgetDeltaText = computed(() => {
  if (budgetDelta.value === null) return ''
  const diff = Math.abs(budgetDelta.value)
  const prefix = budgetDelta.value > 0 ? '超支' : budgetDelta.value < 0 ? '节省' : '持平'
  return `${prefix} ${formatCurrency(diff)} / 人`
})

onMounted(async () => {
  sidebarCollapsed.value = localStorage.getItem(SIDEBAR_KEY) === '1'
  await loadTrip()
})

watch(sidebarCollapsed, (value) => {
  localStorage.setItem(SIDEBAR_KEY, value ? '1' : '0')
})

watch(
  () => route.params.tripId,
  async () => {
    await loadTrip()
  },
)

watch(
  () => currentPlan.value?.days.length,
  (length) => {
    if (!length) return
    if (selectedDay.value >= length) {
      selectedDay.value = 0
    }
  },
)

async function loadTrip() {
  const tripId = Number(route.params.tripId)
  if (!tripId) return

  try {
    await tripStore.fetchTrip(tripId)
    selectedDay.value = 0
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '加载行程失败。')
  }
}

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

function selectDay(index: number) {
  selectedDay.value = index
  activeSection.value = 'editor'
}

function refreshLocalTrip() {
  tripStore.refreshLocalTrip()
}

function addItem() {
  if (!currentDay.value) return
  currentDay.value.items.push(createEmptyItem(selectedDay.value, currentDay.value.items.length))
  tripStore.refreshLocalTrip()
}

function removeItem(itemId: string) {
  if (!currentDay.value) return
  currentDay.value.items = currentDay.value.items.filter((item) => item.id !== itemId)
  tripStore.refreshLocalTrip()
}

function moveItem(itemIndex: number, direction: number) {
  if (!currentDay.value) return
  const list = currentDay.value.items
  const targetIndex = itemIndex + direction
  if (targetIndex < 0 || targetIndex >= list.length) return
  ;[list[itemIndex], list[targetIndex]] = [list[targetIndex], list[itemIndex]]
  tripStore.refreshLocalTrip()
}

function onTagChange(itemIndex: number, event: Event) {
  if (!currentDay.value) return
  const input = event.target as HTMLInputElement
  currentDay.value.items[itemIndex].tags = input.value
    .split(/[,，\n]/)
    .map((item) => item.trim())
    .filter(Boolean)
  tripStore.refreshLocalTrip()
}

function visibleCosts(costs: CostBreakdown) {
  return [
    { key: 'ticket', label: '门票', value: costs.ticket },
    { key: 'dining', label: '餐饮', value: costs.dining },
    { key: 'hotel', label: '住宿', value: costs.hotel },
    { key: 'transport', label: '交通', value: costs.transport },
    { key: 'other', label: '其他', value: costs.other },
  ].filter((item) => Number(item.value) > 0)
}

function resolvedImage(item: TripItem) {
  if (item.image_url?.trim()) {
    return item.image_url
  }
  return ''
}

async function saveTrip() {
  saving.value = true
  errorMessage.value = ''
  feedback.value = ''

  try {
    await tripStore.saveCurrentTrip()
    feedback.value = '行程已保存。'
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '保存失败。')
  } finally {
    saving.value = false
  }
}

async function deleteCurrentTrip() {
  if (!currentTrip.value) return
  if (!window.confirm('确定删除这个行程吗？')) return

  try {
    await tripStore.deleteTrip(currentTrip.value.id)
    await router.push({ name: 'dashboard' })
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '删除失败。')
  }
}

async function exportAsImage() {
  if (!exportTarget.value || !currentPlan.value) return
  exportLoading.value = true
  try {
    const { default: html2canvas } = await import('html2canvas')
    const canvas = await html2canvas(exportTarget.value, {
      backgroundColor: '#f8fafc',
      scale: 2,
      useCORS: true,
    })
    const link = document.createElement('a')
    link.href = canvas.toDataURL('image/png')
    link.download = `${slugify(currentPlan.value.title)}.png`
    link.click()
  } finally {
    exportLoading.value = false
  }
}

async function exportAsPdf() {
  if (!exportTarget.value || !currentPlan.value) return
  exportLoading.value = true
  try {
    const [{ default: html2canvas }, { default: jsPDF }] = await Promise.all([
      import('html2canvas'),
      import('jspdf'),
    ])
    const canvas = await html2canvas(exportTarget.value, {
      backgroundColor: '#f8fafc',
      scale: 2,
      useCORS: true,
    })
    const imageData = canvas.toDataURL('image/png')
    const pdf = new jsPDF('p', 'mm', 'a4')
    const pageWidth = 210
    const pageHeight = 297
    const imageWidth = pageWidth
    const imageHeight = (canvas.height * imageWidth) / canvas.width
    let heightLeft = imageHeight
    let position = 0

    pdf.addImage(imageData, 'PNG', 0, position, imageWidth, imageHeight)
    heightLeft -= pageHeight

    while (heightLeft > 0) {
      position = heightLeft - imageHeight
      pdf.addPage()
      pdf.addImage(imageData, 'PNG', 0, position, imageWidth, imageHeight)
      heightLeft -= pageHeight
    }

    pdf.save(`${slugify(currentPlan.value.title)}.pdf`)
  } finally {
    exportLoading.value = false
  }
}

async function goDashboard() {
  await router.push({ name: 'dashboard' })
}
</script>

<style scoped>
.workspace-header .stack > .status-pill:not(.status-pill--active-provider) {
  display: none;
}
</style>
