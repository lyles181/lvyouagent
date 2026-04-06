<template>
  <section class="model-settings panel-lite">
    <div class="section-header model-settings__header">
      <div>
        <h3>大模型接入</h3>
        <p class="muted small-text">这里可以配置千问和高德的运行时参数。</p>
      </div>
      <span class="status-pill" :class="{ 'status-pill--off': !settings?.dashscope_configured }">
        {{ settings?.dashscope_configured ? '千问已配置' : '千问未配置' }}
      </span>
    </div>

    <div class="model-settings__grid">
      <label class="field field-full">
        <span>DashScope API Key</span>
        <input v-model.trim="form.dashscope_api_key" type="password" placeholder="sk-..." />
        <small v-if="settings?.dashscope_api_key_masked" class="muted">
          当前已保存：{{ settings.dashscope_api_key_masked }}
        </small>
      </label>

      <label class="field">
        <span>模型名称</span>
        <input v-model.trim="form.dashscope_model" type="text" placeholder="qwen-plus" />
      </label>

      <label class="field">
        <span>Base URL</span>
        <input v-model.trim="form.dashscope_base_url" type="text" />
      </label>

      <label class="field field-full">
        <span>高德 Web Key</span>
        <input
          v-model.trim="form.amap_web_key"
          type="password"
          placeholder="用于实时天气、POI 和路线增强"
        />
        <small v-if="settings?.amap_web_key_masked" class="muted">
          当前已保存：{{ settings.amap_web_key_masked }}
        </small>
      </label>
    </div>

    <p v-if="message" class="feedback-line">{{ message }}</p>
    <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

    <div class="model-settings__actions">
      <button class="btn btn-secondary" type="button" :disabled="loading" @click="saveSettings">
        {{ loading ? '保存中...' : '保存配置' }}
      </button>
      <button class="btn btn-ghost" type="button" :disabled="testing" @click="testSettings">
        {{ testing ? '测试中...' : '测试千问连接' }}
      </button>
    </div>

    <div v-if="testResult" class="model-settings__result">
      <strong>{{ testResult.dashscope_connected ? '千问连接成功' : '千问连接失败' }}</strong>
      <p>{{ testResult.dashscope_message }}</p>
      <p>实时数据：{{ testResult.live_data_enabled ? '高德实时数据已启用' : '高德实时数据未启用' }}</p>
    </div>
  </section>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'

import api from '../lib/api'
import type {
  IntegrationSettings,
  IntegrationSettingsUpdate,
  IntegrationTestResponse,
} from '../types'
import { getApiErrorMessage } from '../utils/http'

const settings = ref<IntegrationSettings | null>(null)
const testResult = ref<IntegrationTestResponse | null>(null)
const loading = ref(false)
const testing = ref(false)
const message = ref('')
const errorMessage = ref('')

const form = reactive<Required<IntegrationSettingsUpdate>>({
  dashscope_api_key: '',
  dashscope_base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
  dashscope_model: 'qwen-plus',
  amap_web_key: '',
})

async function loadSettings() {
  try {
    const { data } = await api.get<IntegrationSettings>('/settings/integrations')
    settings.value = data
    form.dashscope_base_url = data.dashscope_base_url
    form.dashscope_model = data.dashscope_model
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '加载配置失败。')
  }
}

async function saveSettings() {
  loading.value = true
  errorMessage.value = ''
  message.value = ''

  try {
    const payload: IntegrationSettingsUpdate = {
      dashscope_api_key: form.dashscope_api_key,
      dashscope_base_url: form.dashscope_base_url,
      dashscope_model: form.dashscope_model,
      amap_web_key: form.amap_web_key,
    }
    const { data } = await api.put<IntegrationSettings>('/settings/integrations', payload)
    settings.value = data
    form.dashscope_api_key = ''
    form.amap_web_key = ''
    message.value = '配置已保存。后续生成时会优先使用千问和实时数据。'
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '保存失败。')
  } finally {
    loading.value = false
  }
}

async function testSettings() {
  testing.value = true
  errorMessage.value = ''
  message.value = ''
  try {
    const { data } = await api.post<IntegrationTestResponse>('/settings/integrations/test')
    testResult.value = data
    message.value = data.dashscope_connected ? '千问连接测试已通过。' : ''
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '测试失败。')
  } finally {
    testing.value = false
  }
}

onMounted(async () => {
  await loadSettings()
})
</script>

<style scoped>
.panel-lite {
  border: 1px solid rgba(226, 232, 240, 0.95);
  border-radius: 22px;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.05);
}

.model-settings {
  display: grid;
  gap: 1rem;
}

.model-settings__header {
  margin-bottom: 0;
}

.model-settings__grid {
  display: grid;
  gap: 0.85rem;
  grid-template-columns: 1fr;
}

.model-settings__actions {
  display: flex;
  gap: 0.7rem;
  flex-wrap: wrap;
}

.model-settings__result {
  border-radius: 18px;
  border: 1px solid rgba(96, 165, 250, 0.22);
  background: rgba(239, 246, 255, 0.95);
  padding: 0.95rem 1rem;
}

.model-settings__result p {
  margin-bottom: 0;
}

.status-pill--off {
  background: rgba(226, 232, 240, 0.85);
  color: #475569;
  border-color: rgba(203, 213, 225, 1);
}

@media (max-width: 720px) {
  .model-settings__actions {
    flex-direction: column;
  }
}
</style>
