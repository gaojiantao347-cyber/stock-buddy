import { request } from './request'

export interface QuoteDTO {
  code: string
  name: string | null
  price: number | null
  change_pct: number | null
  change: number | null
  volume: number | null
  turnover: number | null
  open: number | null
  high: number | null
  low: number | null
  prev_close: number | null
  volume_ratio: number | null
  turnover_rate: number | null
  amplitude: number | null
  pe: number | null
  pb: number | null
  market_cap: number | null
  circulating_market_cap: number | null
}

export type KlinePeriod = 'daily' | 'weekly' | 'monthly' | 'm1' | 'm5' | 'm15' | 'm30' | 'm60'

export interface KlineDTO {
  date: string
  open: number
  close: number
  high: number
  low: number
  volume: number | null
  turnover: number | null
  change_pct: number | null
}

export type Fundamental = Record<string, string | number | null>

export const fetchQuote = (code: string) =>
  request<QuoteDTO>({ method: 'GET', url: `/quote/${code}` })

export const fetchQuoteBatch = (codes: string[]) =>
  request<{ data: Record<string, QuoteDTO | null>; last_updated: number | null }>({
    method: 'GET',
    url: '/quote/batch',
    params: { codes: codes.join(',') },
  }).then((res) => res.data)

export const fetchQuoteStatus = () =>
  request<{ is_trading: boolean }>({ method: 'GET', url: '/quote/status' })

export const fetchKline = (code: string, params: { period: KlinePeriod; days?: number }) =>
  request<KlineDTO[]>({ method: 'GET', url: `/quote/${code}/kline`, params })

export const fetchFundamental = (code: string) =>
  request<Fundamental>({ method: 'GET', url: `/quote/${code}/fundamental` })
