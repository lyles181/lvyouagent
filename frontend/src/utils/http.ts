import axios from 'axios'

type ValidationDetail = {
  loc?: Array<string | number>
  msg?: string
}

export function getApiErrorMessage(error: unknown, fallback: string) {
  if (!axios.isAxiosError(error)) {
    return fallback
  }

  const detail = error.response?.data?.detail as string | ValidationDetail[] | undefined

  if (typeof detail === 'string' && detail.trim()) {
    return detail
  }

  if (Array.isArray(detail) && detail.length) {
    return detail
      .map((item) => {
        const field = Array.isArray(item.loc) ? String(item.loc[item.loc.length - 1] ?? '') : ''
        const message = item.msg || '输入不符合要求'
        return field ? `${field}: ${message}` : message
      })
      .join('；')
  }

  if (error.code === 'ECONNABORTED') {
    return '请求超时，请稍后重试。'
  }

  if (!error.response) {
    return '无法连接到后端，请确认 backend 服务正在运行。'
  }

  return fallback
}
