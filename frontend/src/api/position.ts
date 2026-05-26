import { request } from './request'

export interface Position {
  id: number
  code: string
  name: string | null
  shares: number
  cost_price: number
  current_price: number | null
  market_value: number | null
  profit: number | null
  profit_pct: number | null
  change_pct: number | null
  day_profit: number | null
  created_at: string
  updated_at: string
}

export interface PositionSummary {
  total_cost: number
  total_market_value: number
  total_profit: number
  total_profit_pct: number
  day_profit: number
  position_count: number
}

export interface PositionCreate {
  code: string
  name?: string | null
  shares: number
  cost_price: number
}

export interface PositionUpdate {
  name?: string | null
  shares?: number
  cost_price?: number
}

export interface PositionResponse {
  items: Position[]
  last_updated: number | null
}

export const listPositions = () =>
  request<PositionResponse>({ method: 'GET', url: '/positions' })
export const positionSummary = () =>
  request<PositionSummary>({ method: 'GET', url: '/positions/summary' })
export const addPosition = (body: PositionCreate) =>
  request<Position>({ method: 'POST', url: '/positions', data: body })
export const updatePosition = (id: number, body: PositionUpdate) =>
  request<Position>({ method: 'PUT', url: `/positions/${id}`, data: body })
export const deletePosition = (id: number) =>
  request<{ id: number }>({ method: 'DELETE', url: `/positions/${id}` })
