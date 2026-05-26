import { request } from './request'

export interface Watchlist {
  id: number
  code: string
  name: string | null
  price: number | null
  change_pct: number | null
  volume: number | null
  turnover: number | null
  created_at: string
}

export interface WatchlistCreate {
  code: string
  name?: string | null
}

export interface WatchlistResponse {
  items: Watchlist[]
  last_updated: number | null
}

export const listWatchlist = () =>
  request<WatchlistResponse>({ method: 'GET', url: '/watchlist' })
export const addWatchlist = (body: WatchlistCreate) =>
  request<Watchlist>({ method: 'POST', url: '/watchlist', data: body })
export const deleteWatchlist = (id: number) =>
  request<{ id: number }>({ method: 'DELETE', url: `/watchlist/${id}` })
