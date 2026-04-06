import { ref } from 'vue'
import { defineStore } from 'pinia'

import api from '../lib/api'
import type { PlanningFormPayload, TripListItem, TripRecord } from '../types'
import { normalizeTripRecord, syncDerivedPlanState } from '../utils/planner'

export const useTripStore = defineStore('trips', () => {
  const tripList = ref<TripListItem[]>([])
  const currentTrip = ref<TripRecord | null>(null)

  async function loadTrips() {
    const { data } = await api.get<TripListItem[]>('/trips')
    tripList.value = data
    return data
  }

  async function fetchTrip(tripId: number) {
    const { data } = await api.get<TripRecord>(`/trips/${tripId}`)
    const normalized = normalizeTripRecord(data)
    currentTrip.value = normalized
    return normalized
  }

  async function generateTrip(payload: PlanningFormPayload) {
    const { data } = await api.post<TripRecord>('/trips/plan', payload, {
      timeout: 180000,
    })
    const normalized = normalizeTripRecord(data)
    currentTrip.value = normalized
    await loadTrips()
    return normalized
  }

  async function saveCurrentTrip() {
    if (!currentTrip.value) {
      throw new Error('当前没有可保存的行程')
    }

    const syncedPlan = syncDerivedPlanState(currentTrip.value.plan)
    const { data } = await api.put<TripRecord>(
      `/trips/${currentTrip.value.id}`,
      {
        title: syncedPlan.title,
        plan: syncedPlan,
      },
      {
        timeout: 60000,
      },
    )

    const normalized = normalizeTripRecord(data)
    currentTrip.value = normalized
    await loadTrips()
    return normalized
  }

  async function deleteTrip(tripId: number) {
    await api.delete(`/trips/${tripId}`)
    tripList.value = tripList.value.filter((item) => item.id !== tripId)
    if (currentTrip.value?.id === tripId) {
      currentTrip.value = null
    }
  }

  function refreshLocalTrip() {
    if (!currentTrip.value) return
    currentTrip.value = {
      ...currentTrip.value,
      title: currentTrip.value.plan.title,
      plan: syncDerivedPlanState(currentTrip.value.plan),
    }
  }

  function setCurrentTrip(record: TripRecord | null) {
    currentTrip.value = record
  }

  return {
    tripList,
    currentTrip,
    loadTrips,
    fetchTrip,
    generateTrip,
    saveCurrentTrip,
    deleteTrip,
    refreshLocalTrip,
    setCurrentTrip,
  }
})
