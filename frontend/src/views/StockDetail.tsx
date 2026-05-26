import {
  Alert,
  Button,
  Card,
  Descriptions,
  Drawer,
  Form,
  InputNumber,
  Modal,
  Popconfirm,
  Row,
  Col,
  Segmented,
  Space,
  Statistic,
  Switch,
  Table,
  Tag,
  Typography,
  message,
} from 'antd'
import type { ColumnsType } from 'antd/es/table'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'

import { addPosition } from '../api/position'
import { fetchFundamental, fetchKline, fetchQuote, fetchQuoteStatus, type Fundamental, type KlinePeriod } from '../api/quote'
import {
  addRule,
  deleteRule,
  listRules,
  toggleRule,
  updateRule,
  type Rule,
  type RuleCreate,
} from '../api/rule'
import { addWatchlist } from '../api/watchlist'
import KLineChart from '../components/KLineChart'
import RuleEditor, { describeRuleParams, isSupportedRuleType, ruleTypeLabels } from '../components/RuleEditor'

interface PositionFormValues {
  shares: number
  cost_price: number
}

const periodOptions: Array<{ label: string; value: KlinePeriod }> = [
  { label: '分时', value: 'm1' },
  { label: '5 分', value: 'm5' },
  { label: '15 分', value: 'm15' },
  { label: '30 分', value: 'm30' },
  { label: '60 分', value: 'm60' },
  { label: '日 K', value: 'daily' },
  { label: '周 K', value: 'weekly' },
  { label: '月 K', value: 'monthly' },
]

const fmt = (value?: number | null, digits = 2) =>
  typeof value === 'number' && Number.isFinite(value) ? value.toFixed(digits) : '—'

const fmtMoney = (value?: number | null) => {
  if (typeof value !== 'number' || !Number.isFinite(value)) return '—'
  if (Math.abs(value) >= 100_000_000) return `${(value / 100_000_000).toFixed(2)} 亿`
  if (Math.abs(value) >= 10_000) return `${(value / 10_000).toFixed(2)} 万`
  return value.toFixed(2)
}

const trendColor = (value?: number | null) => {
  if (typeof value !== 'number') return undefined
  if (value > 0) return '#cf1322'
  if (value < 0) return '#389e0d'
  return undefined
}

const fmtValue = (value: unknown) => {
  if (value === null || value === undefined || value === '') return '—'
  if (typeof value === 'number') return Number.isFinite(value) ? String(value) : '—'
  return String(value)
}

function pickFundamental(data: Fundamental | undefined, keywords: string[]) {
  const entry = Object.entries(data ?? {}).find(([key]) => keywords.some((keyword) => key.includes(keyword)))
  return entry?.[1]
}

export default function StockDetail() {
  const { code: routeCode } = useParams()
  const code = routeCode ?? ''
  const validCode = /^\d{6}$/.test(code)
  const qc = useQueryClient()
  const [period, setPeriod] = useState<KlinePeriod>('daily')
  const [positionOpen, setPositionOpen] = useState(false)
  const [ruleOpen, setRuleOpen] = useState(false)
  const [editingRule, setEditingRule] = useState<Rule | null>(null)
  const [togglingId, setTogglingId] = useState<number | null>(null)
  const [positionForm] = Form.useForm<PositionFormValues>()

  const { data: quoteStatus } = useQuery({
    queryKey: ['quote-status'],
    queryFn: fetchQuoteStatus,
    refetchInterval: 60_000,
  })

  const { data: quote, isLoading: quoteLoading } = useQuery({
    queryKey: ['quote', code],
    queryFn: () => fetchQuote(code),
    enabled: validCode,
    refetchInterval: quoteStatus?.is_trading ? 5_000 : false,
    staleTime: quoteStatus?.is_trading ? 5_000 : Infinity,
  })

  const klineDays = period.startsWith('m') ? 0 : 180

  const { data: kline = [], isLoading: klineLoading } = useQuery({
    queryKey: ['kline', code, period],
    queryFn: () => fetchKline(code, { period, days: klineDays }),
    enabled: validCode,
    staleTime: Infinity,
  })

  const { data: fundamental } = useQuery({
    queryKey: ['fundamental', code],
    queryFn: () => fetchFundamental(code),
    enabled: validCode,
    staleTime: Infinity,
  })

  const { data: rules = [], isLoading: rulesLoading } = useQuery({
    queryKey: ['rules', code],
    queryFn: () => listRules({ code }),
    enabled: validCode,
  })

  const fundamentalItems = useMemo(() => {
    const rawItems = Object.entries(fundamental ?? {}).slice(0, 16).map(([key, value]) => ({
      key,
      label: key,
      children: fmtValue(value),
    }))
    if (rawItems.length > 0) return rawItems
    return [
      { key: 'pe', label: 'PE', children: fmt(quote?.pe) },
      { key: 'pb', label: 'PB', children: fmt(quote?.pb) },
      { key: 'market_cap', label: '总市值', children: fmtMoney(quote?.market_cap) },
    ]
  }, [fundamental, quote])

  const overviewItems = [
    { key: 'pe', label: 'PE', children: fmt(quote?.pe) },
    { key: 'pb', label: 'PB', children: fmt(quote?.pb) },
    { key: 'roe', label: 'ROE', children: fmtValue(pickFundamental(fundamental, ['ROE', '净资产收益率'])) },
    { key: 'market_cap', label: '总市值', children: fmtMoney(quote?.market_cap) },
    { key: 'float_cap', label: '流通市值', children: fmtMoney(quote?.circulating_market_cap ?? (pickFundamental(fundamental, ['流通市值']) as number | null | undefined)) },
  ]

  const addWatchlistMutation = useMutation({
    mutationFn: () => addWatchlist({ code, name: quote?.name ?? null }),
    onSuccess: () => {
      message.success('已加入自选')
      qc.invalidateQueries({ queryKey: ['watchlist'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  const addPositionMutation = useMutation({
    mutationFn: (values: PositionFormValues) => addPosition({ code, name: quote?.name ?? null, ...values }),
    onSuccess: () => {
      message.success('持仓已添加')
      setPositionOpen(false)
      positionForm.resetFields()
      qc.invalidateQueries({ queryKey: ['positions'] })
      qc.invalidateQueries({ queryKey: ['position-summary'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  const addRuleMutation = useMutation({
    mutationFn: addRule,
    onSuccess: () => {
      message.success('规则已添加')
      closeRuleDrawer()
      qc.invalidateQueries({ queryKey: ['rules'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  const updateRuleMutation = useMutation({
    mutationFn: ({ id, body }: { id: number; body: Omit<RuleCreate, 'code'> }) => updateRule(id, body),
    onSuccess: () => {
      message.success('规则已保存')
      closeRuleDrawer()
      qc.invalidateQueries({ queryKey: ['rules'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  const toggleRuleMutation = useMutation({
    mutationFn: toggleRule,
    onMutate: (id: number) => setTogglingId(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['rules'] }),
    onError: (e: Error) => message.error(e.message),
    onSettled: () => setTogglingId(null),
  })

  const deleteRuleMutation = useMutation({
    mutationFn: deleteRule,
    onSuccess: () => {
      message.success('规则已删除')
      qc.invalidateQueries({ queryKey: ['rules'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  function openPositionModal() {
    positionForm.resetFields()
    positionForm.setFieldsValue({ cost_price: quote?.price ?? undefined })
    setPositionOpen(true)
  }

  function openCreateRule() {
    setEditingRule(null)
    setRuleOpen(true)
  }

  function openEditRule(rule: Rule) {
    setEditingRule(rule)
    setRuleOpen(true)
  }

  function closeRuleDrawer() {
    setRuleOpen(false)
    setEditingRule(null)
  }

  function handleRuleSubmit(payload: RuleCreate) {
    if (editingRule) {
      updateRuleMutation.mutate({
        id: editingRule.id,
        body: {
          name: payload.name ?? quote?.name ?? null,
          rule_type: payload.rule_type,
          params: payload.params,
          enabled: payload.enabled,
          remark: payload.remark,
        },
      })
      return
    }
    addRuleMutation.mutate({ ...payload, code, name: payload.name ?? quote?.name ?? null })
  }

  const ruleColumns: ColumnsType<Rule> = [
    {
      title: '规则类型',
      dataIndex: 'rule_type',
      width: 140,
      render: (type: string) => (
        <Tag color={isSupportedRuleType(type) ? 'blue' : 'default'}>
          {isSupportedRuleType(type) ? ruleTypeLabels[type] : type}
        </Tag>
      ),
    },
    {
      title: '参数',
      render: (_, row) => describeRuleParams(row.rule_type, row.params),
    },
    {
      title: '启用',
      dataIndex: 'enabled',
      width: 90,
      render: (_, row) => (
        <Switch
          checked={row.enabled}
          loading={togglingId === row.id && toggleRuleMutation.isPending}
          onChange={() => toggleRuleMutation.mutate(row.id)}
        />
      ),
    },
    {
      title: '备注',
      dataIndex: 'remark',
      ellipsis: true,
      render: (remark) => remark || '—',
    },
    {
      title: '操作',
      width: 130,
      render: (_, row) => (
        <Space size="small">
          <Button size="small" disabled={!isSupportedRuleType(row.rule_type)} onClick={() => openEditRule(row)}>编辑</Button>
          <Popconfirm title="删除这条规则？" onConfirm={() => deleteRuleMutation.mutate(row.id)}>
            <Button size="small" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  if (!validCode) return <Alert type="error" message="无效股票代码" description="请在地址中使用 6 位股票代码。" />

  return (
    <div>
      <Space style={{ marginBottom: 16, justifyContent: 'space-between', width: '100%' }} align="start">
        <div>
          <Typography.Title level={4} style={{ margin: 0 }}>
            {quote?.name ?? '个股详情'} <Typography.Text code>{code}</Typography.Text>
          </Typography.Title>
          <Typography.Text type="secondary">行情每 5 秒自动刷新</Typography.Text>
        </div>
        <Space wrap>
          <Button loading={addWatchlistMutation.isPending} onClick={() => addWatchlistMutation.mutate()}>
            加自选
          </Button>
          <Button onClick={openPositionModal}>加持仓</Button>
          <Button type="primary" onClick={openCreateRule}>设规则</Button>
        </Space>
      </Space>

      <Row gutter={[16, 16]}>
        <Col xs={24} md={8}>
          <Card loading={quoteLoading}>
            <Statistic title="当前价" value={fmt(quote?.price)} valueStyle={{ color: trendColor(quote?.change_pct) }} />
            <Typography.Text style={{ color: trendColor(quote?.change_pct) }}>
              涨跌额 {fmt(quote?.change)} / 涨跌幅 {fmt(quote?.change_pct)}%
            </Typography.Text>
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card loading={quoteLoading}>
            <Descriptions size="small" column={1} items={[
              { key: 'open', label: '开盘', children: fmt(quote?.open) },
              { key: 'high', label: '最高', children: fmt(quote?.high) },
              { key: 'low', label: '最低', children: fmt(quote?.low) },
              { key: 'prev_close', label: '昨收', children: fmt(quote?.prev_close) },
            ]} />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card loading={quoteLoading}>
            <Descriptions size="small" column={1} items={[
              { key: 'volume_ratio', label: '量比', children: fmt(quote?.volume_ratio) },
              { key: 'turnover_rate', label: '换手率', children: `${fmt(quote?.turnover_rate)}%` },
              { key: 'volume', label: '成交量', children: fmtMoney(quote?.volume) },
              { key: 'turnover', label: '成交额', children: fmtMoney(quote?.turnover) },
            ]} />
          </Card>
        </Col>

        <Col xs={24} lg={16}>
          <Card
            title="K 线图"
            extra={
              <Segmented
                size="small"
                options={periodOptions}
                value={period}
                onChange={(value) => setPeriod(value as KlinePeriod)}
              />
            }
          >
            <KLineChart data={kline} loading={klineLoading} />
          </Card>
        </Col>
        <Col xs={24} lg={8}>
          <Card title="基本面概览" style={{ marginBottom: 16 }}>
            <Descriptions size="small" column={1} items={overviewItems} />
          </Card>
          <Card title="盘口">
            <Alert type="info" showIcon message="盘口数据暂未接入" description="当前后端未提供买卖盘前 5 档接口，后续在行情接口补齐后可直接接入。" />
          </Card>
        </Col>

        <Col xs={24}>
          <Card title="基本面详情">
            <Descriptions size="small" column={{ xs: 1, md: 2, xl: 3 }} items={fundamentalItems} />
          </Card>
        </Col>

        <Col xs={24}>
          <Card
            title="规则管理"
            extra={<Button type="primary" onClick={openCreateRule}>新增规则</Button>}
          >
            <Table
              rowKey="id"
              size="middle"
              loading={rulesLoading}
              dataSource={rules}
              columns={ruleColumns}
              pagination={{ pageSize: 10 }}
            />
          </Card>
        </Col>
      </Row>

      <Modal
        title={`添加持仓 ${code}`}
        open={positionOpen}
        onCancel={() => setPositionOpen(false)}
        onOk={() => positionForm.submit()}
        confirmLoading={addPositionMutation.isPending}
        destroyOnHidden
      >
        <Form form={positionForm} layout="vertical" onFinish={(values) => addPositionMutation.mutate(values)}>
          <Form.Item name="shares" label="持仓数量" rules={[{ required: true, message: '请输入持仓数量' }]}>
            <InputNumber min={1} precision={0} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="cost_price" label="成本价" rules={[{ required: true, message: '请输入成本价' }]}>
            <InputNumber min={0.01} step={0.01} precision={2} style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>

      <Drawer
        title={editingRule ? `编辑规则 ${code}` : `新增规则 ${code}`}
        width={520}
        open={ruleOpen}
        onClose={closeRuleDrawer}
        destroyOnHidden
      >
        <RuleEditor
          key={editingRule?.id ?? `create-${code}`}
          initialValue={editingRule}
          defaultCode={code}
          submitting={addRuleMutation.isPending || updateRuleMutation.isPending}
          onSubmit={handleRuleSubmit}
          onCancel={closeRuleDrawer}
        />
      </Drawer>
    </div>
  )
}
