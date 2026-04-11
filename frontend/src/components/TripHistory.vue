<template>
  <div class="trip-history">
    <article
      v-for="item in items"
      :key="item.id"
      class="trip-history__card"
      :class="{ 'is-active': item.id === currentId }"
    >
      <div class="trip-history__accent"></div>

      <button class="trip-history__main" type="button" @click="$emit('select', item.id)">
        <div class="trip-history__top">
          <div class="trip-history__title-wrap">
            <div class="trip-history__badges">
              <span class="status-pill small">{{ plannerModeLabel(item.planner_mode) }}</span>
              <span class="trip-history__badge">{{ formatDateLabel(item.start_date) }}</span>
            </div>
            <p class="trip-history__title">{{ item.title }}</p>
          </div>

          <span class="trip-history__link">
            <ArrowUpRight :size="16" />
          </span>
        </div>

        <div class="trip-history__meta-grid">
          <span class="trip-history__meta-item">
            <MapPinned :size="14" />
            {{ item.destination }}
          </span>
          <span class="trip-history__meta-item">
            <CalendarRange :size="14" />
            {{ formatDateRange(item.start_date, item.end_date) }}
          </span>
          <span class="trip-history__meta-item">
            <Wallet :size="14" />
            {{ formatCurrency(item.budget_total) }}
          </span>
          <span class="trip-history__meta-item">
            <Clock3 :size="14" />
            {{ formatRelativeTime(item.updated_at) }}
          </span>
        </div>
      </button>

      <div class="trip-history__actions">
        <button class="trip-history__action trip-history__action--open" type="button" @click="$emit('select', item.id)">
          <ArrowUpRight :size="14" />
          打开
        </button>
        <button class="trip-history__action trip-history__action--delete" type="button" @click="$emit('delete', item.id)">
          <Trash2 :size="14" />
          删除
        </button>
      </div>
    </article>
  </div>
</template>

<script setup lang="ts">
import { ArrowUpRight, CalendarRange, Clock3, MapPinned, Trash2, Wallet } from 'lucide-vue-next'

import type { TripListItem } from '../types'
import { formatCurrency, formatDateLabel } from '../utils/planner'

defineProps<{
  items: TripListItem[]
  currentId: number | null
}>()

defineEmits<{
  select: [tripId: number]
  delete: [tripId: number]
}>()

function formatDateRange(startDate: string, endDate: string) {
  return `${formatDateLabel(startDate)} - ${formatDateLabel(endDate)}`
}

function formatRelativeTime(value: string) {
  const timestamp = new Date(value).getTime()
  if (Number.isNaN(timestamp)) return '刚刚更新'

  const diff = Date.now() - timestamp
  const hours = Math.floor(diff / (1000 * 60 * 60))

  if (hours < 1) return '刚刚更新'
  if (hours < 24) return `${hours} 小时前`

  const days = Math.floor(hours / 24)
  if (days < 30) return `${days} 天前`

  return formatDateLabel(value)
}

function plannerModeLabel(mode: string) {
  if (mode === 'qwen') return 'Qwen'
  if (mode === 'openai') return 'OpenAI'
  return 'Demo'
}
</script>

<style scoped>
.trip-history {
  display: grid;
  gap: 0.95rem;
}

.trip-history__card {
  position: relative;
  border: 1px solid rgba(226, 232, 240, 0.95);
  border-radius: 24px;
  padding: 1rem;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(255, 250, 245, 0.98));
  box-shadow: 0 16px 32px rgba(15, 23, 42, 0.05);
  overflow: hidden;
  transition:
    transform 0.2s ease,
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.trip-history__accent {
  position: absolute;
  inset: 0 auto 0 0;
  width: 4px;
  background: linear-gradient(180deg, #fb923c, #f97316);
  opacity: 0.85;
}

.trip-history__card:hover,
.trip-history__card.is-active {
  transform: translateY(-2px);
  border-color: rgba(249, 115, 22, 0.35);
  box-shadow: 0 20px 36px rgba(249, 115, 22, 0.14);
}

.trip-history__main {
  width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  color: inherit;
  text-align: left;
  cursor: pointer;
  display: grid;
  gap: 0.95rem;
}

.trip-history__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.9rem;
}

.trip-history__title-wrap {
  display: grid;
  gap: 0.55rem;
  min-width: 0;
}

.trip-history__badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}

.trip-history__badge {
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  padding: 0.38rem 0.72rem;
  background: rgba(239, 246, 255, 0.95);
  border: 1px solid rgba(191, 219, 254, 1);
  color: #1d4ed8;
  font-size: 0.75rem;
}

.trip-history__title {
  margin: 0;
  font-size: 1rem;
  line-height: 1.45;
  color: #0f172a;
  font-weight: 800;
}

.trip-history__link {
  width: 2.2rem;
  height: 2.2rem;
  border-radius: 999px;
  display: grid;
  place-items: center;
  background: rgba(255, 237, 213, 0.9);
  color: #c2410c;
  flex-shrink: 0;
}

.trip-history__meta-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.65rem;
}

.trip-history__meta-item {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  min-width: 0;
  padding: 0.65rem 0.75rem;
  border-radius: 16px;
  background: rgba(248, 250, 252, 0.96);
  color: #475569;
  font-size: 0.82rem;
  border: 1px solid rgba(226, 232, 240, 0.95);
}

.trip-history__actions {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.65rem;
  margin-top: 0.9rem;
}

.trip-history__action {
  min-height: 2.5rem;
  border-radius: 16px;
  border: 1px solid transparent;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.45rem;
  font-size: 0.88rem;
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease,
    border-color 0.2s ease;
}

.trip-history__action:hover {
  transform: translateY(-1px);
}

.trip-history__action--open {
  background: rgba(239, 246, 255, 0.98);
  border-color: rgba(191, 219, 254, 1);
  color: #1d4ed8;
}

.trip-history__action--delete {
  background: rgba(254, 242, 242, 0.98);
  border-color: rgba(254, 202, 202, 1);
  color: #dc2626;
}

.small {
  font-size: 0.72rem;
}

@media (max-width: 720px) {
  .trip-history__meta-grid,
  .trip-history__actions {
    grid-template-columns: 1fr;
  }
}
</style>
