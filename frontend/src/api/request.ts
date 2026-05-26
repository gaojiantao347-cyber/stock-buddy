import axios, { type AxiosError, type AxiosRequestConfig } from 'axios'

export interface ApiEnvelope<T = unknown> {
  code: number
  msg: string
  data: T
}

const instance = axios.create({
  baseURL: '/api/v1',
  timeout: 60_000,
})

instance.interceptors.response.use(
  (resp) => resp,
  (err: AxiosError<{ msg?: string }>) => {
    const msg = err.response?.data?.msg || err.message || 'network error'
    return Promise.reject(new Error(msg))
  },
)

export async function request<T = unknown>(config: AxiosRequestConfig): Promise<T> {
  const resp = await instance.request<ApiEnvelope<T>>(config)
  const env = resp.data
  if (env && typeof env === 'object' && 'code' in env) {
    if (env.code !== 0) throw new Error(env.msg || 'request failed')
    return env.data
  }
  return env as unknown as T
}

export const http = instance
