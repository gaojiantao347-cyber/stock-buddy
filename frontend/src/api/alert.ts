import { request } from './request'

export interface AlertRecord {
  id: number
  rule_id: number
  code: string
  trigger_price: number | null
  message: string | null
  sent_success: boolean
  sent_at: string
  rule_type: string | null
  rule_remark: string | null
}

export const todayAlerts = () => request<AlertRecord[]>({ method: 'GET', url: '/alerts/today' })
