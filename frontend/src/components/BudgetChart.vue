<template>
  <div class="budget-chart">
    <div ref="chartRef" class="budget-chart__canvas"></div>
    <div v-if="budget" class="budget-chart__summary">
      <div v-for="item in items" :key="item.label" class="budget-row">
        <span class="budget-row__label">
          <i class="budget-row__dot" :style="{ background: item.color }"></i>
          {{ item.label }}
        </span>
        <strong>{{ formatCurrency(item.value) }}</strong>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'

import type { TripBudget } from '../types'
import { formatCurrency } from '../utils/planner'

const props = defineProps<{
  budget: TripBudget | null
}>()

const chartRef = ref<HTMLDivElement | null>(null)
let chart: echarts.ECharts | null = null

const items = computed(() => {
  if (!props.budget) return []
  return [
    { label: '门票', value: props.budget.ticket, color: '#f97316' },
    { label: '餐饮', value: props.budget.dining, color: '#14b8a6' },
    { label: '住宿', value: props.budget.hotel, color: '#3b82f6' },
    { label: '交通', value: props.budget.transport, color: '#ec4899' },
    { label: '其他', value: props.budget.other, color: '#facc15' },
  ].filter((item) => item.value > 0)
})

function render() {
  if (!chartRef.value || !props.budget) return
  if (!chart) {
    chart = echarts.init(chartRef.value)
  }

  chart.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      valueFormatter: (value: number) => formatCurrency(Number(value)),
    },
    series: [
      {
        type: 'pie',
        radius: ['48%', '74%'],
        center: ['50%', '50%'],
        padAngle: 2,
        label: {
          color: '#334155',
          formatter: '{b}',
        },
        itemStyle: {
          borderColor: '#ffffff',
          borderWidth: 6,
        },
        data: items.value.map((item) => ({
          name: item.label,
          value: item.value,
          itemStyle: { color: item.color },
        })),
      },
    ],
    graphic: [
      {
        type: 'text',
        left: 'center',
        top: '42%',
        style: {
          text: '总预算',
          fill: '#64748b',
          fontFamily: 'Noto Sans SC',
          fontSize: 14,
        },
      },
      {
        type: 'text',
        left: 'center',
        top: '50%',
        style: {
          text: formatCurrency(props.budget.total),
          fill: '#0f172a',
          fontFamily: 'Space Grotesk',
          fontWeight: 700,
          fontSize: 22,
        },
      },
    ],
  })
}

function resize() {
  chart?.resize()
}

onMounted(() => {
  render()
  window.addEventListener('resize', resize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resize)
  chart?.dispose()
})

watch(
  () => props.budget,
  () => render(),
  { deep: true },
)
</script>

<style scoped>
.budget-chart {
  display: grid;
  gap: 1rem;
}

.budget-chart__canvas {
  width: 100%;
  min-height: 280px;
}

.budget-chart__summary {
  display: grid;
  gap: 0.7rem;
}

.budget-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  border: 1px solid rgba(226, 232, 240, 0.95);
  border-radius: 18px;
  padding: 0.9rem 1rem;
  background: rgba(255, 255, 255, 0.96);
}

.budget-row__label {
  display: inline-flex;
  align-items: center;
  gap: 0.7rem;
  color: #334155;
}

.budget-row__dot {
  width: 0.7rem;
  height: 0.7rem;
  border-radius: 999px;
  display: inline-block;
}
</style>
