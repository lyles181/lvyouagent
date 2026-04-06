<template>
  <div class="dashboard">
    <aside class="panel dashboard-sidebar" :class="{ 'is-collapsed': sidebarCollapsed }">
      <div class="dashboard-sidebar__top">
        <button class="nav-icon nav-icon--collapse" type="button" @click="toggleSidebar">
          <PanelLeftClose v-if="!sidebarCollapsed" :size="16" />
          <PanelLeftOpen v-else :size="16" />
        </button>
      </div>

      <div class="dashboard-sidebar__content">
        <div class="dashboard-sidebar__intro">
          <span class="eyebrow">Travel Console</span>
          <h2 v-if="!sidebarCollapsed">旅行控制台</h2>
          <p v-if="!sidebarCollapsed" class="muted">
            这里专门负责填写需求、连接模型和管理历史方案。生成后会进入独立的行程工作台。
          </p>
        </div>

        <div class="user-card">
          <div>
            <strong>{{ authStore.user?.username || '旅行者' }}</strong>
            <p v-if="!sidebarCollapsed">{{ authStore.user?.email || '未登录' }}</p>
          </div>
          <button class="btn btn-ghost" type="button" @click="logout">
            <LogOut :size="16" />
            <span v-if="!sidebarCollapsed">退出</span>
          </button>
        </div>

        <div v-if="!sidebarCollapsed" class="sidebar-metrics">
          <article class="metric-card">
            <span>历史方案</span>
            <strong>{{ tripStore.tripList.length }}</strong>
          </article>
          <article class="metric-card">
            <span>当前模型</span>
            <strong>Qwen</strong>
          </article>
        </div>

        <ModelSettingsCard v-if="!sidebarCollapsed" />

      <section v-if="!sidebarCollapsed" class="dashboard-sidebar__history">
          <div class="section-header">
            <div>
              <h3>历史方案</h3>
              <p class="muted small-text">点击后进入独立行程工作台。</p>
            </div>
          </div>
          <TripHistory
            :items="tripStore.tripList"
            :current-id="latestTrip?.id ?? null"
            @select="openTrip"
            @delete="deleteTrip"
          />
      </section>
      </div>
    </aside>

    <main class="dashboard-main">
      <section class="panel brand-banner">
        <div class="brand-banner__logo" aria-hidden="true">
          <svg viewBox="0 0 120 120" role="presentation">
            <defs>
              <linearGradient id="planeGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#fb923c" />
                <stop offset="100%" stop-color="#f97316" />
              </linearGradient>
            </defs>
            <path
              d="M18 72c0-4.4 3.6-8 8-8h28l19-27c2.8-4 8.3-5.1 12.4-2.4l1.1.7c4 2.8 5.1 8.3 2.4 12.4L77 64h21l10-8.1c2.8-2.3 6.9-2.1 9.5.5l.4.4c2.7 2.7 2.8 7 .2 9.9L107 80.2c-1.4 1.6-3.4 2.5-5.5 2.5H26c-4.4 0-8-3.6-8-8.1V72z"
              fill="url(#planeGradient)"
            />
            <path
              d="M43 88l-8 13h10l11-12.9"
              fill="none"
              stroke="#fb923c"
              stroke-width="7"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <circle cx="34" cy="50" r="6" fill="#fdba74" />
          </svg>
        </div>

        <div class="brand-banner__copy">
          <span class="brand-banner__tag">TRIP PLAN</span>
          <h1>Trip Plan</h1>
          <p>智能旅行规划工作台</p>
        </div>

        <div class="brand-banner__action">
          <button class="btn btn-primary" type="button" :disabled="loading" @click="generateTrip">
            <Sparkles :size="16" />
            {{ loading ? '生成中...' : '生成并进入行程页' }}
          </button>
        </div>
      </section>

      <p v-if="feedback" class="feedback-line">{{ feedback }}</p>
      <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

      <section class="panel-grid panel-grid--2">
        <article class="panel planner-panel">
          <div class="section-header">
            <div>
              <h3>规划参数</h3>
              <p class="muted small-text">完整输入你的偏好，生成后会自动跳转到独立行程页。</p>
            </div>
          </div>

          <div class="form-grid">
            <label class="field">
              <span>目的地</span>
              <input
                v-model.trim="plannerForm.destination"
                type="text"
                placeholder="例如：北京、上海、广州"
              />
            </label>

            <label class="field">
              <span>开始日期</span>
              <input v-model="plannerForm.start_date" type="date" />
            </label>

            <label class="field">
              <span>结束日期</span>
              <input v-model="plannerForm.end_date" type="date" />
            </label>

            <label class="field">
              <span>出行人数</span>
              <input v-model.number="plannerForm.travelers" type="number" min="1" max="12" />
            </label>

            <label class="field">
              <span>预算档位</span>
              <select v-model="plannerForm.budget_level">
                <option value="economy">经济型</option>
                <option value="balanced">均衡型</option>
                <option value="premium">高品质</option>
              </select>
            </label>

            <label class="field">
              <span>人均预算</span>
              <input
                v-model.number="plannerForm.budget_amount_per_person"
                type="number"
                min="0"
                step="100"
                placeholder="例如：1500"
              />
            </label>

            <label class="field">
              <span>交通偏好</span>
              <select v-model="plannerForm.preferred_transport">
                <option value="mixed">智能混合</option>
                <option value="walking">以步行为主</option>
                <option value="public">公共交通</option>
                <option value="taxi">出租 / 网约车</option>
              </select>
            </label>

            <label class="field">
              <span>行程节奏</span>
              <select v-model="plannerForm.pace">
                <option value="relaxed">轻松慢游</option>
                <option value="balanced">张弛有度</option>
                <option value="intensive">高密度探索</option>
              </select>
            </label>

            <label class="field">
              <span>酒店风格</span>
              <input
                v-model.trim="plannerForm.hotel_style"
                type="text"
                placeholder="设计感酒店 / 高性价比 / 度假型"
              />
            </label>

            <label class="field field-full">
              <span>兴趣偏好（原文会交给大模型分析）</span>
              <input
                v-model.trim="plannerForm.interests_text"
                type="text"
                placeholder="历史文化, 博物馆, 在地美食"
              />
            </label>

            <label class="field field-full">
              <span>餐饮偏好（原文会交给大模型分析）</span>
              <input
                v-model.trim="plannerForm.food_preferences_text"
                type="text"
                placeholder="地方菜, 早茶, 咖啡馆"
              />
            </label>

            <label class="field field-full">
              <span>补充说明</span>
              <textarea
                v-model.trim="plannerForm.notes"
                rows="5"
                placeholder="例如：希望路线顺一点，不要太赶，喜欢夜景和老城区。"
              ></textarea>
            </label>
          </div>
        </article>

        <article class="panel preview-panel">
          <div class="section-header">
            <div>
              <h3>工作流说明</h3>
              <p class="muted small-text">这里不再展开方案总览、地图、预算和编辑器。</p>
            </div>
          </div>

          <div class="stack">
            <div class="summary-cards summary-cards--three">
              <article class="summary-card">
                <span>控制台</span>
                <strong>参数输入</strong>
              </article>
              <article class="summary-card">
                <span>生成后</span>
                <strong>独立行程页</strong>
              </article>
              <article class="summary-card">
                <span>导航方式</span>
                <strong>左侧切换模块</strong>
              </article>
            </div>

            <div v-if="latestTrip" class="summary-card">
              <span>最近方案</span>
              <strong>{{ latestTrip.title }}</strong>
              <p class="muted">{{ latestTrip.destination }} · {{ formatCurrency(latestTrip.budget_total) }}</p>
              <div class="preview-actions">
                <button class="btn btn-secondary" type="button" @click="openTrip(latestTrip.id)">
                  打开最近行程
                </button>
              </div>
            </div>
          </div>
        </article>
      </section>
    </main>
  </div>
</template>

<script setup lang="ts">
import { LogOut, PanelLeftClose, PanelLeftOpen, Sparkles } from 'lucide-vue-next'
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import ModelSettingsCard from '../components/ModelSettingsCard.vue'
import TripHistory from '../components/TripHistory.vue'
import { useAuthStore } from '../stores/auth'
import { useTripStore } from '../stores/trips'
import type { PlanningFormPayload } from '../types'
import { getApiErrorMessage } from '../utils/http'
import { formatCurrency } from '../utils/planner'

const SIDEBAR_KEY = 'trip_plan_dashboard_sidebar_collapsed'

const router = useRouter()
const authStore = useAuthStore()
const tripStore = useTripStore()

const loading = ref(false)
const errorMessage = ref('')
const feedback = ref('')
const sidebarCollapsed = ref(false)

const plannerForm = reactive<PlanningFormPayload>({
  destination: '广州',
  start_date: offsetDate(14),
  end_date: offsetDate(16),
  travelers: 2,
  budget_level: 'balanced',
  budget_amount_per_person: 1500,
  interests: [],
  interests_text: '历史文化, 博物馆, 在地美食',
  preferred_transport: 'mixed',
  food_preferences: [],
  food_preferences_text: '地方菜, 早茶',
  hotel_style: '设计感酒店',
  pace: 'balanced',
  notes: '希望路线顺一点，不要太赶。',
  user_prompt: '',
})

const latestTrip = computed(() => tripStore.tripList[0] ?? null)

onMounted(async () => {
  sidebarCollapsed.value = localStorage.getItem(SIDEBAR_KEY) === '1'

  try {
    await tripStore.loadTrips()
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '加载历史方案失败。')
  }
})

watch(sidebarCollapsed, (value) => {
  localStorage.setItem(SIDEBAR_KEY, value ? '1' : '0')
})

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

function offsetDate(offset: number) {
  const date = new Date()
  date.setDate(date.getDate() + offset)
  return date.toISOString().slice(0, 10)
}

function parseTagInput(value: string) {
  return value
    .split(/[,，\n]/)
    .map((item) => item.trim())
    .filter(Boolean)
}

function payloadFromForm(): PlanningFormPayload {
  const interests = parseTagInput(plannerForm.interests_text)
  const foodPreferences = parseTagInput(plannerForm.food_preferences_text)
  const userPrompt = [
    `目的地：${plannerForm.destination}`,
    `开始日期：${plannerForm.start_date}`,
    `结束日期：${plannerForm.end_date}`,
    `出行人数：${plannerForm.travelers}`,
    `预算档位：${plannerForm.budget_level}`,
    `人均预算：${plannerForm.budget_amount_per_person ?? '未填写'}`,
    `交通偏好：${plannerForm.preferred_transport}`,
    `行程节奏：${plannerForm.pace}`,
    `酒店风格：${plannerForm.hotel_style}`,
    `兴趣偏好原文：${plannerForm.interests_text || '无'}`,
    `餐饮偏好原文：${plannerForm.food_preferences_text || '无'}`,
    `补充说明原文：${plannerForm.notes || '无'}`,
  ].join('\n')

  return {
    ...plannerForm,
    interests,
    food_preferences: foodPreferences,
    user_prompt: userPrompt,
  }
}

async function generateTrip() {
  loading.value = true
  errorMessage.value = ''
  feedback.value = ''

  try {
    const trip = await tripStore.generateTrip(payloadFromForm())
    feedback.value = '方案已生成，正在进入行程工作台。'
    await router.push({ name: 'trip-detail', params: { tripId: trip.id } })
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '生成失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}

async function openTrip(tripId: number) {
  await router.push({ name: 'trip-detail', params: { tripId } })
}

async function deleteTrip(tripId: number) {
  if (!window.confirm('确定删除这个方案吗？')) return

  try {
    await tripStore.deleteTrip(tripId)
    feedback.value = '方案已删除。'
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '删除失败，请稍后重试。')
  }
}

async function logout() {
  authStore.logout()
  tripStore.setCurrentTrip(null)
  await router.push('/login')
}
</script>
