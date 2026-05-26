import { Alert as AntdAlert, Card, Col, Empty, Row, Space, Statistic, Table, Tag, Typography } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'

import { todayAlerts, type AlertRecord } from '../api/alert'
import { positionSummary } from '../api/position'
import { listWatchlist, type Watchlist } from '../api/watchlist'

const REFRESH_INTERVAL = 10_000

const ruleTypeText: Record<string, string> = {
  stop_loss: '止损',
  stop_profit: '止盈',
  price: '价格',
  ma: '均线',
}

const fmt = (v: number | null | undefined, digits = 2) =>
  v == null ? '—' : v.toLocaleString('zh-CN', { minimumFractionDigits: digits, maximumFractionDigits: digits })

const fmtPct = (v: number | null | undefined) =>
  v == null ? '—' : `${v >= 0 ? '+' : ''}${v.toFixed(2)}%`

const colorByValue = (v: number | null | undefined) =>
  v == null ? undefined : v > 0 ? '#cf1322' : v < 0 ? '#3f8600' : undefined

const fmtTime = (v: string) => {
  const date = new Date(v)
  return Number.isNaN(date.getTime()) ? v : date.toLocaleString('zh-CN', { hour12: false })
}

export default function Dashboard() {
  const summaryQuery = useQuery({
    queryKey: ['positions', 'summary'],
    queryFn: positionSummary,
    refetchInterval: REFRESH_INTERVAL,
  })
  const alertsQuery = useQuery({
    queryKey: ['alerts', 'today'],
    queryFn: todayAlerts,
    refetchInterval: REFRESH_INTERVAL,
  })
  const watchlistQuery = useQuery({
    queryKey: ['watchlist'],
    queryFn: listWatchlist,
    refetchInterval: REFRESH_INTERVAL,
  })

  const summary = summaryQuery.data
  const watchlist = watchlistQuery.data?.items ?? []
  const withChange = watchlist.filter((item) => item.change_pct != null)
  const topGainers = [...withChange]
    .filter((item) => (item.change_pct ?? 0) > 0)
    .sort((a, b) => (b.change_pct ?? 0) - (a.change_pct ?? 0))
    .slice(0, 5)
  const topLosers = [...withChange]
    .filter((item) => (item.change_pct ?? 0) < 0)
    .sort((a, b) => (a.change_pct ?? 0) - (b.change_pct ?? 0))
    .slice(0, 5)
  const errors = [summaryQuery.error, alertsQuery.error, watchlistQuery.error].filter(Boolean) as Error[]

  const alertColumns: ColumnsType<AlertRecord> = [
    { title: '时间', dataIndex: 'sent_at', width: 170, render: fmtTime },
    {
      title: '代码',
      dataIndex: 'code',
      width: 100,
      render: (code) => <Link to={`/stock/${code}`}>{code}</Link>,
    },
    {
      title: '规则',
      dataIndex: 'rule_type',
      width: 90,
      render: (v) => <Tag>{v ? ruleTypeText[v] ?? v : '—'}</Tag>,
    },
    { title: '触发价', dataIndex: 'trigger_price', width: 100, align: 'right', render: (v) => fmt(v) },
    {
      title: '消息',
      dataIndex: 'message',
      render: (v) => <Typography.Text>{v || '—'}</Typography.Text>,
    },
    {
      title: '推送',
      dataIndex: 'sent_success',
      width: 90,
      render: (v) => <Tag color={v ? 'green' : 'red'}>{v ? '成功' : '失败'}</Tag>,
    },
  ]

  const trendColumns: ColumnsType<Watchlist> = [
    {
      title: '代码',
      dataIndex: 'code',
      width: 100,
      render: (code) => <Link to={`/stock/${code}`}>{code}</Link>,
    },
    { title: '名称', dataIndex: 'name', width: 120, render: (v) => v || '—' },
    { title: '现价', dataIndex: 'price', width: 100, align: 'right', render: (v) => fmt(v) },
    {
      title: '涨跌幅',
      dataIndex: 'change_pct',
      width: 100,
      align: 'right',
      render: (v) => <span style={{ color: colorByValue(v) }}>{fmtPct(v)}</span>,
    },
  ]

  const renderTrendTable = (title: string, data: Watchlist[]) => (
    <Card title={title} loading={watchlistQuery.isLoading}>
      <Table
        rowKey="id"
        size="small"
        dataSource={data}
        columns={trendColumns}
        pagination={false}
        locale={{ emptyText: <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="暂无数据" /> }}
      />
    </Card>
  )

  return (
    <div>
      <Space style={{ marginBottom: 16, justifyContent: 'space-between', width: '100%' }}>
        <Typography.Title level={4} style={{ margin: 0 }}>仪表盘</Typography.Title>
        <Typography.Text type="secondary">每 10 秒自动刷新</Typography.Text>
      </Space>

      {errors.length > 0 && (
        <AntdAlert
          type="warning"
          showIcon
          style={{ marginBottom: 16 }}
          message="部分数据加载失败"
          description={errors.map((e) => e.message).join('；')}
        />
      )}

      <Row gutter={[16, 16]} style={{ marginBottom: 16 }}>
        <Col xs={24} md={8}>
          <Card loading={summaryQuery.isLoading}>
            <Statistic
              title="今日盈亏"
              value={summary ? fmt(summary.day_profit) : '—'}
              valueStyle={{ color: colorByValue(summary?.day_profit) }}
            />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card loading={summaryQuery.isLoading}>
            <Statistic title="总市值" value={summary ? fmt(summary.total_market_value) : '—'} />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card loading={summaryQuery.isLoading}>
            <Statistic
              title="总浮盈"
              value={summary ? fmt(summary.total_profit) : '—'}
              suffix={summary ? `(${fmtPct(summary.total_profit_pct)})` : undefined}
              valueStyle={{ color: colorByValue(summary?.total_profit) }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} xl={14}>
          <Card title="今日触发" loading={alertsQuery.isLoading}>
            <Table
              rowKey="id"
              size="middle"
              dataSource={alertsQuery.data ?? []}
              columns={alertColumns}
              pagination={false}
              scroll={{ x: 760 }}
              locale={{ emptyText: <Empty image={Empty.PRESENTED_IMAGE_SIMPLE} description="今日暂无触发" /> }}
            />
          </Card>
        </Col>
        <Col xs={24} xl={10}>
          <Space direction="vertical" size={16} style={{ width: '100%' }}>
            {renderTrendTable('自选股涨幅 TOP 5', topGainers)}
            {renderTrendTable('自选股跌幅 TOP 5', topLosers)}
          </Space>
        </Col>
      </Row>
    </div>
  )
}
