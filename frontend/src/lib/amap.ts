import * as AMapLoader from '@amap/amap-jsapi-loader'

let amapPromise: Promise<any> | null = null

export function hasAmapConfig() {
  return Boolean(import.meta.env.VITE_AMAP_JS_KEY)
}

export async function loadAmap() {
  const key = import.meta.env.VITE_AMAP_JS_KEY
  const securityJsCode = import.meta.env.VITE_AMAP_SECURITY_CODE

  if (!key) {
    throw new Error('未配置高德 JS API Key')
  }

  if (securityJsCode) {
    window._AMapSecurityConfig = {
      securityJsCode,
    }
  }

  if (!amapPromise) {
    amapPromise = AMapLoader.load({
      key,
      version: '2.0',
      plugins: ['AMap.Scale', 'AMap.ToolBar'],
    }).catch((error) => {
      amapPromise = null
      throw error
    })
  }

  return amapPromise
}
