<template>
  <div class="auth-page">
    <section class="auth-shell">
      <div class="auth-intro">
        <span class="eyebrow">AI TRAVEL STUDIO</span>
        <h1>把复杂旅行规划，变成一份会自己思考的路线图。</h1>
        <p>
          LingTrip AI 集成千问、多智能体规划、地图可视化与预算管理，让目的地、日期和偏好在几秒内变成一套可执行的旅行方案。
        </p>

        <div class="feature-grid">
          <article class="feature-card">
            <span>智能规划</span>
            <p>自动生成景点、餐饮、酒店与节奏安排。</p>
          </article>
          <article class="feature-card">
            <span>地图联动</span>
            <p>点位、路线与编辑结果实时联动更新。</p>
          </article>
          <article class="feature-card">
            <span>预算控制</span>
            <p>门票、交通、住宿和餐饮一目了然。</p>
          </article>
        </div>
      </div>

      <form class="panel auth-card" @submit.prevent="submit">
        <div class="auth-card__header">
          <span class="status-pill">欢迎回来</span>
          <h2>登录智能旅行助手</h2>
          <p>继续编辑你的行程，或生成新的旅行方案。</p>
        </div>

        <label class="field">
          <span>邮箱</span>
          <input v-model.trim="form.email" type="email" placeholder="name@example.com" required />
        </label>

        <label class="field">
          <span>密码</span>
          <input v-model="form.password" type="password" placeholder="请输入密码" required />
        </label>

        <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

        <button class="btn btn-primary" :disabled="loading" type="submit">
          {{ loading ? '登录中...' : '进入控制台' }}
        </button>

        <p class="auth-card__footer">
          还没有账号？
          <RouterLink to="/register">立即注册</RouterLink>
        </p>
      </form>
    </section>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'

import { useAuthStore } from '../stores/auth'
import { getApiErrorMessage } from '../utils/http'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const errorMessage = ref('')
const form = reactive({
  email: '',
  password: '',
})

async function submit() {
  loading.value = true
  errorMessage.value = ''
  try {
    await authStore.login(form)
    await router.push('/dashboard')
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '登录失败，请检查账号和密码后重试。')
  } finally {
    loading.value = false
  }
}
</script>
