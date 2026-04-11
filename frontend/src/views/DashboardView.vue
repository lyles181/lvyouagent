<template>
  <div class="dashboard" :class="{ 'is-sidebar-collapsed': sidebarCollapsed }">
    <aside class="panel dashboard-sidebar" :class="{ 'is-collapsed': sidebarCollapsed }">
      <div class="dashboard-sidebar__top">
        <button class="nav-icon nav-icon--collapse" type="button" @click="toggleSidebar">
          <PanelLeftClose v-if="!sidebarCollapsed" :size="16" />
          <PanelLeftOpen v-else :size="16" />
        </button>
      </div>

      <div class="dashboard-sidebar__content">
        <section class="dashboard-sidebar__hero">
          <h2 v-if="!sidebarCollapsed">旅行控制台</h2>
          <p v-if="!sidebarCollapsed" class="muted">
            用侧边栏管理模型接入、快速操作和历史方案，生成后跳转到独立行程工作台。
          </p>
          <div class="dashboard-sidebar__chips">
            <span class="sidebar-pill sidebar-pill--orange">Qwen 分析</span>
            <span class="sidebar-pill sidebar-pill--blue">Amap 实时地图</span>
          </div>
        </section>

        <div class="user-card user-card--dashboard">
          <div class="user-card__profile">
            <span class="user-avatar">{{ userInitial }}</span>
            <div v-if="!sidebarCollapsed">
              <strong>{{ authStore.user?.username || '旅行者' }}</strong>
              <p>{{ authStore.user?.email || '未登录邮箱' }}</p>
            </div>
          </div>

          <button class="btn btn-ghost user-card__logout" type="button" @click="logout">
            <LogOut :size="16" />
            <span v-if="!sidebarCollapsed">退出</span>
          </button>
        </div>

        <div v-if="sidebarCollapsed" class="dashboard-sidebar__collapsed-actions">
          <button
            class="nav-icon"
            type="button"
            title="模型接入"
            aria-label="打开模型接入"
            @click="openModelSettings"
          >
            <Bot :size="16" />
          </button>
          <button
            class="nav-icon"
            type="button"
            title="规划参数"
            aria-label="查看规划参数"
            @click="scrollToPlanner"
          >
            <Route :size="16" />
          </button>
          <button
            class="nav-icon"
            type="button"
            title="历史方案"
            aria-label="查看历史方案"
            @click="scrollToHistory"
          >
            <History :size="16" />
          </button>
        </div>

        <div v-if="!sidebarCollapsed" class="dashboard-sidebar__quick">
          <button class="sidebar-action sidebar-action--primary" type="button" :disabled="loading" @click="generateTrip">
            <span class="sidebar-action__icon">
              <Sparkles :size="16" />
            </span>
            <span class="sidebar-action__text">
              <strong>{{ loading ? '生成中...' : '开始生成方案' }}</strong>
              <span>直接进入独立行程页</span>
            </span>
          </button>

          <button class="sidebar-action" type="button" @click="scrollToPlanner">
            <span class="sidebar-action__icon sidebar-action__icon--blue">
              <Route :size="16" />
            </span>
            <span class="sidebar-action__text">
              <strong>查看规划参数</strong>
              <span>快速定位到主编辑面板</span>
            </span>
          </button>

          <button class="sidebar-action" type="button" @click="openModelSettings">
            <span class="sidebar-action__icon">
              <Bot :size="16" />
            </span>
            <span class="sidebar-action__text">
              <strong>模型接入</strong>
              <span>直接定位到 Qwen / OpenAI 配置区</span>
            </span>
          </button>

          <button
            class="sidebar-action"
            type="button"
            :disabled="!latestTrip"
            @click="openLatestTrip"
          >
            <span class="sidebar-action__icon sidebar-action__icon--teal">
              <History :size="16" />
            </span>
            <span class="sidebar-action__text">
              <strong>打开最近方案</strong>
              <span>{{ latestTrip ? latestTrip.title : '暂无历史方案' }}</span>
            </span>
          </button>
        </div>

        <div v-if="!sidebarCollapsed" class="sidebar-metrics">
          <article class="metric-card metric-card--orange">
            <span>历史方案</span>
            <strong>{{ tripStore.tripList.length }}</strong>
          </article>
          <article class="metric-card metric-card--blue">
            <span>当前模型</span>
            <strong>Qwen</strong>
          </article>
        </div>

        <div v-if="!sidebarCollapsed" ref="modelSettingsRef" class="dashboard-sidebar__model-settings">
          <ModelSettingsCard />
        </div>

        <section
          v-if="!sidebarCollapsed"
          ref="historySectionRef"
          class="dashboard-sidebar__history"
        >
          <div class="section-header">
            <div>
              <h3>历史方案</h3>
              <p class="muted small-text">固定在侧栏底部，点击后进入独立行程工作台。</p>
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
      <section class="panel brand-banner brand-banner--console">
        <div class="brand-banner__logo-wrap">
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
          <span class="brand-banner__halo brand-banner__halo--one"></span>
          <span class="brand-banner__halo brand-banner__halo--two"></span>
        </div>

        <div class="brand-banner__copy">
          <span class="brand-banner__tag">Trip Plan Console</span>
          <h1>Trip Plan</h1>
          <p>
            把你输入的原话交给千问分析，结合实时地图、预算和实景照片检索，生成可编辑的完整旅程。
          </p>

          <div class="brand-banner__feature-list">
            <span class="hero-pill hero-pill--orange">原文直送 Qwen</span>
            <span class="hero-pill hero-pill--blue">实时地图路线</span>
            <span class="hero-pill hero-pill--teal">真实景点照片</span>
          </div>
        </div>

        <div class="brand-banner__action brand-banner__action--stack">
          <button class="btn btn-primary" type="button" :disabled="loading" @click="generateTrip">
            <Sparkles :size="16" />
            {{ loading ? '正在生成...' : '生成并进入行程页' }}
          </button>
          <button
            class="btn btn-ghost"
            type="button"
            :disabled="!latestTrip"
            @click="openLatestTrip"
          >
            <ArrowUpRight :size="16" />
            打开最近方案
          </button>
        </div>
      </section>

      <p v-if="feedback" class="feedback-line">{{ feedback }}</p>
      <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

      <div class="dashboard-workbench">
        <section ref="plannerPanelRef" class="panel planner-panel">
          <div class="planner-panel__header">
            <div>
              <span class="eyebrow eyebrow--blue">Planner</span>
              <h3>规划参数工作区</h3>
              <p class="muted small-text">
                目的地、日期、预算、偏好和补充说明都会作为原始输入交给大模型综合分析。
              </p>
            </div>

            <div class="planner-panel__actions">
              <button class="btn btn-soft" type="button" @click="resetPlanner">恢复默认</button>
              <button class="btn btn-primary" type="button" :disabled="loading" @click="generateTrip">
                <Sparkles :size="16" />
                生成行程
              </button>
            </div>
          </div>

          <div class="planner-chipbar">
            <span class="planner-chip planner-chip--orange">{{ plannerForm.destination || '目的地待定' }}</span>
            <span class="planner-chip planner-chip--blue">{{ budgetLevelLabel }}</span>
            <span class="planner-chip planner-chip--teal">{{ paceLabel }}</span>
            <span class="planner-chip planner-chip--pink">
              {{ plannerForm.budget_amount_per_person ? `人均 ¥${plannerForm.budget_amount_per_person}` : '未填预算目标' }}
            </span>
          </div>

          <div class="planner-sections">
            <section class="planner-group planner-group--accent">
              <div class="planner-group__header">
                <div class="planner-group__title">
                  <span class="planner-group__icon planner-group__icon--orange">
                    <MapPinned :size="18" />
                  </span>
                  <div>
                    <h4>基础行程信息</h4>
                    <p class="muted small-text">先确定城市、日期和出行人数，后面的偏好会围绕这部分约束展开。</p>
                  </div>
                </div>
              </div>

              <div class="form-grid form-grid--planner">
                <label class="field">
                  <span>目的地</span>
                  <input
                    v-model.trim="plannerForm.destination"
                    type="text"
                    placeholder="例如：广州、北京、上海"
                  />
                </label>

                <label class="field">
                  <span>出行人数</span>
                  <input v-model.number="plannerForm.travelers" type="number" min="1" max="12" />
                </label>

                <label class="field">
                  <span>开始日期</span>
                  <input v-model="plannerForm.start_date" type="date" />
                </label>

                <label class="field">
                  <span>结束日期</span>
                  <input v-model="plannerForm.end_date" type="date" />
                </label>
              </div>
            </section>

            <section class="planner-group">
              <div class="planner-group__header">
                <div class="planner-group__title">
                  <span class="planner-group__icon planner-group__icon--blue">
                    <Wallet :size="18" />
                  </span>
                  <div>
                    <h4>预算与节奏</h4>
                    <p class="muted small-text">预算档位、人均目标预算、交通偏好和行程节奏都会一起传给千问。</p>
                  </div>
                </div>
              </div>

              <div class="form-grid form-grid--planner">
                <label class="field field-full">
                  <span>预算档位</span>
                  <div class="choice-group">
                    <button
                      v-for="option in budgetLevelOptions"
                      :key="option.value"
                      class="choice-chip"
                      :class="{ 'is-active': plannerForm.budget_level === option.value }"
                      type="button"
                      @click="plannerForm.budget_level = option.value"
                    >
                      {{ option.label }}
                    </button>
                  </div>
                </label>

                <label class="field">
                  <span>人均预算目标</span>
                  <input
                    v-model.number="plannerForm.budget_amount_per_person"
                    type="number"
                    min="0"
                    step="100"
                    placeholder="例如：1500"
                  />
                </label>

                <label class="field">
                  <span>酒店风格</span>
                  <input
                    v-model.trim="plannerForm.hotel_style"
                    type="text"
                    placeholder="例如：设计感酒店 / 高性价比 / 度假型"
                  />
                </label>

                <label class="field field-full">
                  <span>交通偏好</span>
                  <div class="choice-group choice-group--wide">
                    <button
                      v-for="option in transportOptions"
                      :key="option.value"
                      class="choice-chip choice-chip--compact"
                      :class="{ 'is-active': plannerForm.preferred_transport === option.value }"
                      type="button"
                      @click="plannerForm.preferred_transport = option.value"
                    >
                      {{ option.label }}
                    </button>
                  </div>
                </label>

                <label class="field field-full">
                  <span>行程节奏</span>
                  <div class="choice-group">
                    <button
                      v-for="option in paceOptions"
                      :key="option.value"
                      class="choice-chip"
                      :class="{ 'is-active': plannerForm.pace === option.value }"
                      type="button"
                      @click="plannerForm.pace = option.value"
                    >
                      {{ option.label }}
                    </button>
                  </div>
                </label>
              </div>
            </section>

            <section class="planner-group">
              <div class="planner-group__header">
                <div class="planner-group__title">
                  <span class="planner-group__icon planner-group__icon--teal">
                    <BrainCircuit :size="18" />
                  </span>
                  <div>
                    <h4>偏好与补充说明</h4>
                    <p class="muted small-text">这一组输入会直接保留你的原始表述，给大模型做语义理解和实时攻略推理。</p>
                  </div>
                </div>
              </div>

              <div class="form-grid form-grid--planner">
                <label class="field field-full">
                  <span>兴趣偏好原文</span>
                  <input
                    v-model.trim="plannerForm.interests_text"
                    type="text"
                    placeholder="例如：历史文化、博物馆、城市夜景、在地美食"
                  />
                  <div class="suggestion-row">
                    <button
                      v-for="tag in interestSuggestions"
                      :key="tag"
                      class="suggestion-chip"
                      type="button"
                      @click="appendKeyword('interests_text', tag)"
                    >
                      + {{ tag }}
                    </button>
                  </div>
                </label>

                <label class="field field-full">
                  <span>餐饮偏好原文</span>
                  <input
                    v-model.trim="plannerForm.food_preferences_text"
                    type="text"
                    placeholder="例如：早茶、地方菜、咖啡馆、宵夜"
                  />
                  <div class="suggestion-row">
                    <button
                      v-for="tag in foodSuggestions"
                      :key="tag"
                      class="suggestion-chip suggestion-chip--blue"
                      type="button"
                      @click="appendKeyword('food_preferences_text', tag)"
                    >
                      + {{ tag }}
                    </button>
                  </div>
                </label>

                <label class="field field-full">
                  <span>补充说明</span>
                  <textarea
                    v-model.trim="plannerForm.notes"
                    rows="5"
                    placeholder="例如：希望路线更顺一点，不要太赶，喜欢夜景、老城区和本地特色体验。"
                  ></textarea>
                </label>
              </div>
            </section>
          </div>
        </section>

        <aside class="dashboard-rail">
          <section class="panel dashboard-rail__card dashboard-rail__card--analysis">
            <div class="section-header">
              <div>
                <span class="eyebrow eyebrow--teal">AI Input</span>
                <h3>千问收到的关键信息</h3>
                <p class="muted small-text">控制台里的每一项都会参与推理，不会只看目的地一个字段。</p>
              </div>
            </div>

            <div class="dashboard-rail__facts">
              <article v-for="fact in railFacts" :key="fact.label" class="fact-chip">
                <span>{{ fact.label }}</span>
                <strong>{{ fact.value }}</strong>
              </article>
            </div>
          </section>

          <section class="panel dashboard-rail__card">
            <div class="section-header">
              <div>
                <span class="eyebrow eyebrow--orange">Recent</span>
                <h3>最近方案</h3>
                <p class="muted small-text">保持独立打开，不再塞回控制台下面。</p>
              </div>
            </div>

            <div v-if="latestTrip" class="summary-card summary-card--highlight">
              <span>{{ latestTrip.destination }}</span>
              <strong>{{ latestTrip.title }}</strong>
              <p class="muted">{{ formatCurrency(latestTrip.budget_total) }}</p>
              <div class="preview-actions">
                <button class="btn btn-secondary" type="button" @click="openTrip(latestTrip.id)">
                  打开最近行程
                </button>
              </div>
            </div>

            <div v-else class="empty-state empty-state--compact">
              <p>还没有历史方案，生成一次之后会自动出现在侧栏底部。</p>
            </div>
          </section>

          <section class="panel dashboard-rail__card">
            <div class="section-header">
              <div>
                <span class="eyebrow eyebrow--blue">Workflow</span>
                <h3>生成流程</h3>
                <p class="muted small-text">控制台负责输入，行程页负责总览、地图、预算和编辑。</p>
              </div>
            </div>

            <div class="flow-list">
              <div class="flow-item">
                <strong>1. 整理需求</strong>
                <span>把你的原始文本、预算和日期一起交给千问分析。</span>
              </div>
              <div class="flow-item">
                <strong>2. 获取实时信息</strong>
                <span>地图、路线和景点实景照片来自实时工具，不做图片生成。</span>
              </div>
              <div class="flow-item">
                <strong>3. 进入工作台</strong>
                <span>生成完成后跳转到独立行程页，继续编辑预算、路线和导出。</span>
              </div>
            </div>

            <button class="rail-link" type="button" @click="scrollToHistory">
              <History :size="18" />
              <div>
                <strong>查看历史方案区</strong>
                <span>快速滚动到左侧底部历史列表</span>
              </div>
            </button>
          </section>
        </aside>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import {
  ArrowUpRight,
  Bot,
  BrainCircuit,
  History,
  LogOut,
  MapPinned,
  PanelLeftClose,
  PanelLeftOpen,
  Route,
  Sparkles,
  Wallet,
} from 'lucide-vue-next'
import { computed, nextTick, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import ModelSettingsCard from '../components/ModelSettingsCard.vue'
import TripHistory from '../components/TripHistory.vue'
import { useAuthStore } from '../stores/auth'
import { useTripStore } from '../stores/trips'
import type { BudgetLevel, PlanningFormPayload, TransportMode } from '../types'
import { getApiErrorMessage } from '../utils/http'
import { formatCurrency } from '../utils/planner'

const SIDEBAR_KEY = 'trip_plan_dashboard_sidebar_collapsed'

const budgetLevelOptions: Array<{ value: BudgetLevel; label: string }> = [
  { value: 'economy', label: '经济型' },
  { value: 'balanced', label: '均衡型' },
  { value: 'premium', label: '高品质' },
]

const transportOptions: Array<{ value: TransportMode; label: string }> = [
  { value: 'mixed', label: '智能混合' },
  { value: 'walking', label: '以步行为主' },
  { value: 'public', label: '公共交通' },
  { value: 'taxi', label: '出租 / 网约车' },
]

const paceOptions: Array<{ value: PlanningFormPayload['pace']; label: string }> = [
  { value: 'relaxed', label: '轻松慢游' },
  { value: 'balanced', label: '张弛有度' },
  { value: 'intensive', label: '高密度探索' },
]

const interestSuggestions = ['历史文化', '博物馆', '城市地标', '夜景', '在地美食', '拍照出片']
const foodSuggestions = ['早茶', '地方菜', '咖啡馆', '夜宵', '老字号', '甜品']

const router = useRouter()
const authStore = useAuthStore()
const tripStore = useTripStore()

const loading = ref(false)
const errorMessage = ref('')
const feedback = ref('')
const sidebarCollapsed = ref(false)
const plannerPanelRef = ref<HTMLElement | null>(null)
const modelSettingsRef = ref<HTMLElement | null>(null)
const historySectionRef = ref<HTMLElement | null>(null)

function offsetDate(offset: number) {
  const date = new Date()
  date.setDate(date.getDate() + offset)
  return date.toISOString().slice(0, 10)
}

function createPlannerForm(): PlanningFormPayload {
  return {
    destination: '广州',
    start_date: offsetDate(14),
    end_date: offsetDate(16),
    travelers: 2,
    budget_level: 'balanced',
    budget_amount_per_person: 1500,
    interests: [],
    interests_text: '历史文化、博物馆、在地美食',
    preferred_transport: 'mixed',
    food_preferences: [],
    food_preferences_text: '地方菜、早茶、咖啡馆',
    hotel_style: '设计感酒店',
    pace: 'balanced',
    notes: '希望路线更顺一点，不要太赶，喜欢夜景和老城区。',
    user_prompt: '',
  }
}

const plannerForm = reactive<PlanningFormPayload>(createPlannerForm())

const latestTrip = computed(() => tripStore.tripList[0] ?? null)

const userInitial = computed(() => {
  const name = authStore.user?.username?.trim()
  return name ? name.slice(0, 1).toUpperCase() : 'T'
})

const budgetLevelLabel = computed(() => {
  return budgetLevelOptions.find((item) => item.value === plannerForm.budget_level)?.label ?? '预算档位待定'
})

const paceLabel = computed(() => {
  return paceOptions.find((item) => item.value === plannerForm.pace)?.label ?? '节奏待定'
})

const transportLabel = computed(() => {
  return transportOptions.find((item) => item.value === plannerForm.preferred_transport)?.label ?? '智能混合'
})

const railFacts = computed(() => {
  return [
    {
      label: '目的地',
      value: plannerForm.destination || '待补充',
    },
    {
      label: '出行时间',
      value:
        plannerForm.start_date && plannerForm.end_date
          ? `${plannerForm.start_date} 至 ${plannerForm.end_date}`
          : '待补充',
    },
    {
      label: '预算目标',
      value: plannerForm.budget_amount_per_person
        ? `人均 ¥${plannerForm.budget_amount_per_person} / ${budgetLevelLabel.value}`
        : budgetLevelLabel.value,
    },
    {
      label: '交通与节奏',
      value: `${transportLabel.value} · ${paceLabel.value}`,
    },
    {
      label: '兴趣偏好',
      value: plannerForm.interests_text || '待补充',
    },
    {
      label: '餐饮偏好',
      value: plannerForm.food_preferences_text || '待补充',
    },
  ]
})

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

async function ensureSidebarExpanded() {
  if (!sidebarCollapsed.value) return
  sidebarCollapsed.value = false
  await nextTick()
}

function parseTagInput(value: string) {
  return value
    .split(/[,，\n]/)
    .map((item) => item.trim())
    .filter(Boolean)
}

function normalizeBudgetAmount(value: number | null) {
  const numeric = Number(value)
  if (!Number.isFinite(numeric) || numeric <= 0) {
    return null
  }
  return numeric
}

function payloadFromForm(): PlanningFormPayload {
  const interests = parseTagInput(plannerForm.interests_text)
  const foodPreferences = parseTagInput(plannerForm.food_preferences_text)
  const budgetAmount = normalizeBudgetAmount(plannerForm.budget_amount_per_person)
  const userPrompt = [
    `目的地：${plannerForm.destination}`,
    `开始日期：${plannerForm.start_date}`,
    `结束日期：${plannerForm.end_date}`,
    `出行人数：${plannerForm.travelers}`,
    `预算档位：${budgetLevelLabel.value}`,
    `人均预算目标：${budgetAmount ? `¥${budgetAmount}` : '未填写'}`,
    `交通偏好：${transportLabel.value}`,
    `行程节奏：${paceLabel.value}`,
    `酒店风格：${plannerForm.hotel_style || '未填写'}`,
    `兴趣偏好原文：${plannerForm.interests_text || '未填写'}`,
    `餐饮偏好原文：${plannerForm.food_preferences_text || '未填写'}`,
    `补充说明原文：${plannerForm.notes || '未填写'}`,
  ].join('\n')

  return {
    ...plannerForm,
    budget_amount_per_person: budgetAmount,
    interests,
    food_preferences: foodPreferences,
    user_prompt: userPrompt,
  }
}

function appendKeyword(field: 'interests_text' | 'food_preferences_text', keyword: string) {
  const current = parseTagInput(plannerForm[field])
  if (current.includes(keyword)) return
  plannerForm[field] = current.length ? `${current.join('，')}，${keyword}` : keyword
}

function resetPlanner() {
  Object.assign(plannerForm, createPlannerForm())
  feedback.value = '已恢复默认规划参数。'
  errorMessage.value = ''
}

function scrollToPlanner() {
  plannerPanelRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

async function openModelSettings() {
  await ensureSidebarExpanded()
  modelSettingsRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

async function scrollToHistory() {
  await ensureSidebarExpanded()
  historySectionRef.value?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
}

async function generateTrip() {
  loading.value = true
  errorMessage.value = ''
  feedback.value = ''

  try {
    const trip = await tripStore.generateTrip(payloadFromForm())
    feedback.value = '方案已生成，正在进入独立行程工作台。'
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

async function openLatestTrip() {
  if (!latestTrip.value) return
  await openTrip(latestTrip.value.id)
}

async function deleteTrip(tripId: number) {
  if (!window.confirm('确定删除这个历史方案吗？')) return

  try {
    await tripStore.deleteTrip(tripId)
    feedback.value = '历史方案已删除。'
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
