import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import api, { TOKEN_STORAGE_KEY } from '../lib/api'
import type { AuthResponse, User } from '../types'

export const useAuthStore = defineStore('auth', () => {
  const token = ref<string | null>(localStorage.getItem(TOKEN_STORAGE_KEY))
  const user = ref<User | null>(null)
  const initialized = ref(false)

  const isAuthenticated = computed(() => Boolean(token.value))

  function setToken(nextToken: string | null) {
    token.value = nextToken
    if (nextToken) {
      localStorage.setItem(TOKEN_STORAGE_KEY, nextToken)
    } else {
      localStorage.removeItem(TOKEN_STORAGE_KEY)
    }
  }

  async function bootstrap() {
    if (!token.value) {
      initialized.value = true
      return
    }

    try {
      const { data } = await api.get<User>('/auth/me')
      user.value = data
    } catch {
      logout()
    } finally {
      initialized.value = true
    }
  }

  async function login(payload: { email: string; password: string }) {
    const { data } = await api.post<AuthResponse>('/auth/login', payload)
    setToken(data.access_token)
    user.value = data.user
    return data
  }

  async function register(payload: { username: string; email: string; password: string }) {
    const { data } = await api.post<AuthResponse>('/auth/register', payload)
    setToken(data.access_token)
    user.value = data.user
    return data
  }

  function logout() {
    setToken(null)
    user.value = null
  }

  return {
    token,
    user,
    initialized,
    isAuthenticated,
    bootstrap,
    login,
    register,
    logout,
  }
})
