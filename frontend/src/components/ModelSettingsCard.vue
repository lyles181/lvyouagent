<template>
  <section class="model-settings panel-lite">
    <div class="model-settings__masthead">
      <div>
        <span class="eyebrow eyebrow--blue">Model Access</span>
        <h3>双模型与实时数据接入</h3>
        <p class="muted small-text">
          可以同时配置 Qwen 和 OpenAI，并指定当前生效模型。高德继续负责实时天气、POI、地理编码和路线。
        </p>
      </div>

      <div class="model-settings__status">
        <span class="status-pill">{{ settings?.active_model_label || 'Qwen' }} Active</span>
        <span class="status-pill" :class="{ 'status-pill--off': !settings?.dashscope_configured }">
          {{ settings?.dashscope_configured ? 'Qwen Ready' : 'Qwen Missing' }}
        </span>
        <span class="status-pill status-pill--blue" :class="{ 'status-pill--offblue': !settings?.openai_configured }">
          {{ settings?.openai_configured ? 'OpenAI Ready' : 'OpenAI Missing' }}
        </span>
      </div>
    </div>

    <section class="model-settings__block">
      <div class="model-settings__block-head">
        <span class="model-settings__icon model-settings__icon--orange">
          <Bot :size="18" />
        </span>
        <div>
          <strong>当前生效模型</strong>
          <p>ItineraryAgent、偏好分析和工具调用链都会优先走这里选择的 provider。</p>
        </div>
      </div>

      <div class="choice-group choice-group--wide">
        <button
          class="choice-chip"
          :class="{ 'is-active': form.active_model_provider === 'qwen' }"
          type="button"
          @click="form.active_model_provider = 'qwen'"
        >
          Qwen
        </button>
        <button
          class="choice-chip"
          :class="{ 'is-active': form.active_model_provider === 'openai' }"
          type="button"
          @click="form.active_model_provider = 'openai'"
        >
          OpenAI
        </button>
      </div>
    </section>

    <div class="model-settings__stack">
      <section class="model-settings__block">
        <div class="model-settings__block-head">
          <span class="model-settings__icon model-settings__icon--orange">
            <BrainCircuit :size="18" />
          </span>
          <div>
            <strong>Qwen / DashScope</strong>
            <p>适合中文旅行规划、原文理解和 DashScope OpenAI 兼容模式 function calling。</p>
          </div>
        </div>

        <div class="model-settings__grid">
          <label class="field">
            <span>DashScope API Key</span>
            <input v-model.trim="form.dashscope_api_key" type="password" placeholder="sk-..." />
            <small v-if="settings?.dashscope_api_key_masked" class="muted">
              已保存：{{ settings.dashscope_api_key_masked }}
            </small>
          </label>

          <label class="field">
            <span>Qwen Model</span>
            <input v-model.trim="form.dashscope_model" type="text" placeholder="qwen-plus" />
          </label>

          <label class="field">
            <span>Qwen Base URL</span>
            <input v-model.trim="form.dashscope_base_url" type="text" />
          </label>
        </div>
      </section>

      <section class="model-settings__block">
        <div class="model-settings__block-head">
          <span class="model-settings__icon model-settings__icon--blue">
            <Globe :size="18" />
          </span>
          <div>
            <strong>OpenAI</strong>
            <p>可与 Qwen 共存，切换后由 OpenAI 模型接管偏好分析、行程生成和工具调度。</p>
          </div>
        </div>

        <div class="model-settings__grid">
          <label class="field">
            <span>OpenAI API Key</span>
            <input v-model.trim="form.openai_api_key" type="password" placeholder="sk-..." />
            <small v-if="settings?.openai_api_key_masked" class="muted">
              已保存：{{ settings.openai_api_key_masked }}
            </small>
          </label>

          <label class="field">
            <span>OpenAI Model</span>
            <input v-model.trim="form.openai_model" type="text" placeholder="gpt-4o-mini" />
          </label>

          <label class="field">
            <span>OpenAI Base URL</span>
            <input v-model.trim="form.openai_base_url" type="text" placeholder="https://api.openai.com/v1" />
          </label>
        </div>
      </section>

      <section class="model-settings__block">
        <div class="model-settings__block-head">
          <span class="model-settings__icon model-settings__icon--blue">
            <MapPinned :size="18" />
          </span>
          <div>
            <strong>高德实时工具</strong>
            <p>ItineraryAgent 的 `get_weather`、`search_pois`、`geocode_place`、`get_route` 都依赖这里的 Key。</p>
          </div>
        </div>

        <div class="model-settings__grid">
          <label class="field">
            <span>Amap Web Service Key</span>
            <input
              v-model.trim="form.amap_web_key"
              type="password"
              placeholder="用于天气、POI、地理编码和路线"
            />
            <small v-if="settings?.amap_web_key_masked" class="muted">
              已保存：{{ settings.amap_web_key_masked }}
            </small>
          </label>
        </div>
      </section>
    </div>

    <p v-if="message" class="feedback-line">{{ message }}</p>
    <p v-if="errorMessage" class="form-error">{{ errorMessage }}</p>

    <div class="model-settings__tips">
      <span class="model-settings__tip">
        <ImageIcon :size="14" />
        景点图片继续走实时检索，不生成假图
      </span>
      <span class="model-settings__tip">
        <ShieldCheck :size="14" />
        后端会保存脱敏后的连接配置，前端只显示 mask
      </span>
    </div>

    <div class="model-settings__actions">
      <button class="btn btn-primary" type="button" :disabled="loading" @click="saveSettings">
        {{ loading ? '保存中...' : '保存配置' }}
      </button>
      <button class="btn btn-secondary" type="button" :disabled="testing" @click="testSettings">
        {{ testing ? '测试中...' : '测试模型连接' }}
      </button>
    </div>

    <div v-if="testResult" class="model-settings__result">
      <strong>
        {{ testResult.active_model_connected ? `${activeProviderLabel} 可用` : `${activeProviderLabel} 不可用` }}
      </strong>
      <p>{{ testResult.active_model_message }}</p>
      <p>Qwen: {{ testResult.dashscope_message }}</p>
      <p>OpenAI: {{ testResult.openai_message }}</p>
      <p>{{ testResult.live_data_enabled ? 'Amap live tools enabled.' : 'Amap live tools not enabled yet.' }}</p>
    </div>
  </section>
</template>

<script setup lang="ts">
import { Bot, BrainCircuit, Globe, ImageIcon, MapPinned, ShieldCheck } from 'lucide-vue-next'
import { computed, onMounted, reactive, ref } from 'vue'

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
  active_model_provider: 'qwen',
  dashscope_api_key: '',
  dashscope_base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1',
  dashscope_model: 'qwen-plus',
  openai_api_key: '',
  openai_base_url: 'https://api.openai.com/v1',
  openai_model: 'gpt-4o-mini',
  amap_web_key: '',
})

const activeProviderLabel = computed(() => {
  const provider = testResult.value?.active_model_provider ?? form.active_model_provider
  return provider === 'openai' ? 'OpenAI' : 'Qwen'
})

async function loadSettings() {
  try {
    const { data } = await api.get<IntegrationSettings>('/settings/integrations')
    settings.value = data
    form.active_model_provider = data.active_model_provider
    form.dashscope_base_url = data.dashscope_base_url
    form.dashscope_model = data.dashscope_model
    form.openai_base_url = data.openai_base_url
    form.openai_model = data.openai_model
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '加载模型配置失败。')
  }
}

async function saveSettings() {
  loading.value = true
  errorMessage.value = ''
  message.value = ''

  try {
    const payload: IntegrationSettingsUpdate = {
      active_model_provider: form.active_model_provider,
      dashscope_api_key: form.dashscope_api_key,
      dashscope_base_url: form.dashscope_base_url,
      dashscope_model: form.dashscope_model,
      openai_api_key: form.openai_api_key,
      openai_base_url: form.openai_base_url,
      openai_model: form.openai_model,
      amap_web_key: form.amap_web_key,
    }
    const { data } = await api.put<IntegrationSettings>('/settings/integrations', payload)
    settings.value = data
    form.dashscope_api_key = ''
    form.openai_api_key = ''
    form.amap_web_key = ''
    message.value = `配置已保存，当前生效模型为 ${data.active_model_label}。`
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '保存配置失败。')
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
    message.value = data.active_model_connected ? '当前生效模型连接测试通过。' : ''
  } catch (error) {
    errorMessage.value = getApiErrorMessage(error, '测试连接失败。')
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
  border-radius: 26px;
  padding: 1rem;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(255, 250, 245, 0.96));
  box-shadow: 0 14px 30px rgba(15, 23, 42, 0.05);
}

.model-settings {
  display: grid;
  gap: 1rem;
}

.model-settings__masthead {
  display: grid;
  gap: 0.8rem;
}

.model-settings__masthead h3 {
  margin: 0.55rem 0 0.35rem;
}

.model-settings__status {
  display: flex;
  flex-wrap: wrap;
  gap: 0.55rem;
}

.model-settings__stack {
  display: grid;
  gap: 0.9rem;
}

.model-settings__block {
  display: grid;
  gap: 0.9rem;
  border: 1px solid rgba(226, 232, 240, 0.92);
  border-radius: 22px;
  padding: 1rem;
  background: rgba(255, 255, 255, 0.88);
}

.model-settings__block-head {
  display: flex;
  align-items: flex-start;
  gap: 0.85rem;
}

.model-settings__block-head strong {
  display: block;
  font-size: 0.98rem;
}

.model-settings__block-head p {
  margin: 0.25rem 0 0;
  color: #64748b;
  font-size: 0.88rem;
  line-height: 1.6;
}

.model-settings__icon {
  width: 2.5rem;
  height: 2.5rem;
  border-radius: 16px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
}

.model-settings__icon--orange {
  background: rgba(255, 237, 213, 0.95);
  color: #c2410c;
}

.model-settings__icon--blue {
  background: rgba(239, 246, 255, 0.95);
  color: #1d4ed8;
}

.model-settings__grid {
  display: grid;
  gap: 0.85rem;
}

.model-settings__tips {
  display: grid;
  gap: 0.65rem;
}

.model-settings__tip {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 0.9rem;
  border-radius: 16px;
  background: rgba(248, 250, 252, 0.96);
  border: 1px solid rgba(226, 232, 240, 0.95);
  color: #475569;
  font-size: 0.86rem;
}

.model-settings__actions {
  display: grid;
  gap: 0.7rem;
  grid-template-columns: repeat(2, minmax(0, 1fr));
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

.status-pill--offblue {
  background: rgba(241, 245, 249, 0.96);
  color: #64748b;
  border-color: rgba(226, 232, 240, 0.98);
}

@media (max-width: 720px) {
  .model-settings__actions {
    grid-template-columns: 1fr;
  }
}
</style>
