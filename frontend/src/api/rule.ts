import { request } from './request'

export type RuleType = 'stop_loss' | 'stop_profit' | 'price' | 'ma'
export type PriceOp = '<' | '>' | '<=' | '>='
export type MaDirection = 'break_up' | 'break_down'

export interface Rule {
  id: number
  code: string
  name: string | null
  rule_type: RuleType | string
  params: Record<string, unknown>
  enabled: boolean
  remark: string | null
  created_at: string
  updated_at: string
}

export interface RuleCreate {
  code: string
  name?: string | null
  rule_type: RuleType
  params: Record<string, unknown>
  enabled?: boolean
  remark?: string | null
}

export interface RuleUpdate {
  name?: string | null
  rule_type?: RuleType
  params?: Record<string, unknown>
  enabled?: boolean
  remark?: string | null
}

export interface RuleListParams {
  code?: string
  enabled?: boolean
}

export const listRules = (params?: RuleListParams) =>
  request<Rule[]>({ method: 'GET', url: '/rules', params })

export const addRule = (body: RuleCreate) =>
  request<Rule>({ method: 'POST', url: '/rules', data: body })

export const updateRule = (id: number, body: RuleUpdate) =>
  request<Rule>({ method: 'PUT', url: `/rules/${id}`, data: body })

export const toggleRule = (id: number) =>
  request<Rule>({ method: 'PATCH', url: `/rules/${id}/toggle` })

export const deleteRule = (id: number) =>
  request<{ id: number }>({ method: 'DELETE', url: `/rules/${id}` })
