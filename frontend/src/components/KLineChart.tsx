import { Empty } from 'antd'
import type { EChartsOption } from 'echarts'
import ReactECharts from 'echarts-for-react'
import { useMemo } from 'react'

import type { KlineDTO } from '../api/quote'

interface Props {
  data: KlineDTO[]
  loading?: boolean
  height?: number
}

function calcMA(rows: KlineDTO[], period: number) {
  return rows.map((_, index) => {
    if (index < period - 1) return null
    const sum = rows
      .slice(index - period + 1, index + 1)
      .reduce((total, item) => total + item.close, 0)
    return Number((sum / period).toFixed(2))
  })
}

export default function KLineChart({ data, loading, height = 420 }: Props) {
  const rows = useMemo(
    () => [...data].sort((a, b) => a.date.localeCompare(b.date)),
    [data],
  )

  const option = useMemo<EChartsOption>(() => {
    const dates = rows.map((item) => item.date)
    return {
      animation: false,
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'cross' },
        formatter: (params: any) => {
          const items = Array.isArray(params) ? params : [params]
          const date = items[0]?.axisValue ?? ''
          let html = `<div style="font-weight:600;margin-bottom:4px">${date}</div>`
          let row: KlineDTO | undefined
          for (const item of items) {
            const color = item.color ?? '#333'
            if (item.seriesType === 'candlestick') {
              row = rows[item.dataIndex]
              if (row) {
                html += `<div style="display:flex;gap:8px;align-items:center;margin-top:2px">
                  <span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${color};flex-shrink:0"></span>
                  <span>开盘 ${row.open}</span><span>收盘 ${row.close}</span><span>最低 ${row.low}</span><span>最高 ${row.high}</span>
                </div>`
              }
            } else {
              const val = item.data != null ? Number(item.data).toFixed(2) : '—'
              html += `<div style="display:flex;gap:8px;align-items:center;margin-top:2px">
                <span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${color};flex-shrink:0"></span>
                <span>${item.seriesName ?? ''} ${val}</span>
              </div>`
            }
          }
          if (row && row.change_pct != null) {
            const pctColor = row.change_pct >= 0 ? '#cf1322' : '#389e0d'
            const pctStr = `${row.change_pct > 0 ? '+' : ''}${row.change_pct}%`
            html += `<div style="margin-top:6px;padding-top:6px;border-top:1px solid #e8e8e8;color:${pctColor};font-weight:600">
              ${row.close}  ${pctStr}
            </div>`
          }
          return html
        },
      },
      legend: { top: 0, data: ['K线', '5日均线', '10日均线', '20日均线'] },
      grid: { left: 48, right: 24, top: 48, bottom: 72 },
      xAxis: { type: 'category', data: dates, boundaryGap: false },
      yAxis: { scale: true },
      dataZoom: [
        { type: 'inside', start: 60, end: 100 },
        { type: 'slider', start: 60, end: 100, height: 24, bottom: 24 },
      ],
      series: [
        {
          name: 'K线',
          type: 'candlestick',
          data: rows.map((item) => [item.open, item.close, item.low, item.high]),
          itemStyle: {
            color: '#cf1322',
            color0: '#389e0d',
            borderColor: '#cf1322',
            borderColor0: '#389e0d',
          },
        },
        { name: '5日均线', type: 'line', data: calcMA(rows, 5), smooth: true, symbol: 'none' },
        { name: '10日均线', type: 'line', data: calcMA(rows, 10), smooth: true, symbol: 'none' },
        { name: '20日均线', type: 'line', data: calcMA(rows, 20), smooth: true, symbol: 'none' },
      ],
    }
  }, [rows])

  if (!loading && rows.length === 0) return <Empty description="暂无 K 线数据" />

  return <ReactECharts option={option} showLoading={loading} notMerge style={{ height }} />
}
