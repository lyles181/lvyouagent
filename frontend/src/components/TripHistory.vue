<template>
  <div class="trip-history">
    <article
      v-for="item in items"
      :key="item.id"
      class="trip-history__card"
      :class="{ 'is-active': item.id === currentId }"
    >
      <button class="trip-history__main" type="button" @click="$emit('select', item.id)">
        <div class="trip-history__top">
          <div>
            <p class="trip-history__title">{{ item.title }}</p>
            <p class="trip-history__meta">{{ item.destination }} · {{ formatDateLabel(item.start_date) }}</p>
          </div>
          <span class="status-pill small">{{ item.planner_mode === 'qwen' ? 'Qwen' : 'Demo' }}</span>
        </div>
        <div class="trip-history__bottom">
          <span>{{ formatCurrency(item.budget_total) }}</span>
        </div>
      </button>
      <button class="icon-ghost trip-history__delete" type="button" @click="$emit('delete', item.id)">
        删除
      </button>
    </article>
  </div>
</template>

<script setup lang="ts">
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
</script>

<style scoped>
.trip-history {
  display: grid;
  gap: 0.9rem;
}

.trip-history__card {
  border: 1px solid rgba(209, 213, 219, 0.9);
  border-radius: 20px;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.95);
  box-shadow: 0 10px 30px rgba(15, 23, 42, 0.05);
  transition:
    transform 0.2s ease,
    border-color 0.2s ease,
    box-shadow 0.2s ease;
}

.trip-history__main {
  width: 100%;
  padding: 0;
  border: 0;
  background: transparent;
  color: inherit;
  text-align: left;
  cursor: pointer;
}

.trip-history__card:hover,
.trip-history__card.is-active {
  transform: translateY(-2px);
  border-color: rgba(249, 115, 22, 0.35);
  box-shadow: 0 18px 32px rgba(249, 115, 22, 0.12);
}

.trip-history__top,
.trip-history__bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.8rem;
}

.trip-history__bottom {
  margin-top: 1rem;
  color: #475569;
}

.trip-history__delete {
  margin-top: 0.8rem;
}

.trip-history__title {
  margin: 0;
  color: #0f172a;
  font-weight: 700;
}

.trip-history__meta {
  margin: 0.3rem 0 0;
  color: #64748b;
  font-size: 0.9rem;
}

.icon-ghost {
  border: 0;
  background: transparent;
  color: #dc2626;
  cursor: pointer;
}

.small {
  font-size: 0.72rem;
}
</style>
