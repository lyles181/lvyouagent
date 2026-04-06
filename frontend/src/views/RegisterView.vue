<template>
  <div class="auth-page">
    <section class="auth-shell">
      <div class="auth-intro">
        <span class="eyebrow">MULTI-AGENT TRAVEL OPS</span>
        <h1>创建账号后，你就拥有一套真正能协助旅行决策的智能工作台。</h1>
        <p>
          注册后即可体验注册登录、AI 行程规划、地图可视化、预算追踪、行程编辑以及 PDF / 图片导出完整流程。
        </p>

        <div class="feature-grid">
          <article class="feature-card">
            <span>可编辑结果</span>
            <p>不是一次性回答，而是可以继续调优的旅行方案。</p>
          </article>
          <article class="feature-card">
            <span>高级界面</span>
            <p>控制台式布局，适合展示完整项目复杂度。</p>
          </article>
          <article class="feature-card">
            <span>完整项目</span>
            <p>前后端分离、认证、持久化和说明文档都已纳入。</p>
          </article>
        </div>
      </div>

      <form class="panel auth-card" @submit.prevent="submit">
        <div class="auth-card__header">
          <span class="status-pill">创建账号</span>
          <h2>注册 LingTrip AI</h2>
          <p>创建完成后会自动登录并进入主控制台。</p>
        </div>

        <label class="field">
          <span>用户名</span>
          <input
            v-model.trim="form.username"
            type="text"
            minlength="3"
            placeholder="例如：traveler_01"
            required
          />
        </label>

        <label class="field">
          <span>邮箱</span>
          <input v-model.trim="form.email" type="email" placeholder="name@example.com" required />
        </label>

        <label class="field">
          <span>密码</span>
          <input v-model="form.password" type="password" minlength="6" placeholder="至少 6 位" required />
        </label>

        <label class="field">
          <span>确认密码</span>
          <input v-model="confirmPassword" type="password" minlength="6" placeholder="再次输入密码" required />
        </label>

        <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

        <button class="btn btn-primary" :disabled="loading" type="submit">
          {{ loading ? '注册中...' : '创建并进入系统' }}
        </button>

        <p class="auth-card__footer">
          已有账号？
          <RouterLink to="/login">返回登录</RouterLink>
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
const confirmPassword = ref('')
const form = reactive({
  username: '',
  email: '',
  password: '',
})

async function submit() {
  if (form.username.trim().length < 3) {
    errorMessage.value = '用户名至少需要 3 个字符。'
    return
  }

  if (form.password !== confirmPassword.value) {
    errorMessage.value = '两次输入的密码不一致。'
    return
  }

  loading.value = true
  errorMessage.value = ''
  try {
    await authStore.register(form)
    await router.push('/dashboard')
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '注册失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}
</script>
