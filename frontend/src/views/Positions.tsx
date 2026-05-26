import { Button, Form, InputNumber, Modal, Popconfirm, Space, Table, Typography, message } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef } from 'react'
import { Link } from 'react-router-dom'

import {
  addPosition,
  deletePosition,
  listPositions,
  updatePosition,
  type Position,
  type PositionUpdate,
} from '../api/position'
import StockSearch from '../components/StockSearch'
import { usePositionStore } from '../stores/position'

const fmt = (v: number | null, digits = 2) =>
  v == null ? '—' : v.toLocaleString('zh-CN', { minimumFractionDigits: digits, maximumFractionDigits: digits })

const fmtPct = (v: number | null) =>
  v == null ? '—' : `${v >= 0 ? '+' : ''}${v.toFixed(2)}%`

const colorByPct = (v: number | null) => (v == null ? undefined : v > 0 ? '#cf1322' : v < 0 ? '#3f8600' : undefined)

interface FormValues {
  code: string
  shares: number
  cost_price: number
}

export default function Positions() {
  const qc = useQueryClient()
  const ui = usePositionStore()
  const [form] = Form.useForm<FormValues>()
  // 保存 StockSearch 异步回填的名称，提交时一并带上
  const nameRef = useRef<string | undefined>(undefined)

  const { data, isLoading } = useQuery({
    queryKey: ['positions'],
    queryFn: listPositions,
    refetchInterval: 10_000,
  })

  const items = data?.items ?? []
  const lastUpdated = data?.last_updated

  useEffect(() => {
    if (ui.modalOpen) {
      if (ui.editing) {
        form.setFieldsValue({
          code: ui.editing.code,
          shares: ui.editing.shares,
          cost_price: ui.editing.cost_price,
        })
        nameRef.current = ui.editing.name ?? undefined
      } else {
        form.resetFields()
        nameRef.current = undefined
      }
    }
  }, [ui.modalOpen, ui.editing, form])

  const addMutation = useMutation({
    mutationFn: addPosition,
    onSuccess: () => {
      message.success('添加成功')
      qc.invalidateQueries({ queryKey: ['positions'] })
      ui.close()
    },
    onError: (e: Error) => message.error(e.message),
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, body }: { id: number; body: PositionUpdate }) => updatePosition(id, body),
    onSuccess: () => {
      message.success('修改成功')
      qc.invalidateQueries({ queryKey: ['positions'] })
      ui.close()
    },
    onError: (e: Error) => message.error(e.message),
  })

  const delMutation = useMutation({
    mutationFn: deletePosition,
    onSuccess: () => {
      message.success('已删除')
      qc.invalidateQueries({ queryKey: ['positions'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  async function handleOk() {
    const values = await form.validateFields()
    if (ui.editing) {
      updateMutation.mutate({
        id: ui.editing.id,
        body: { shares: values.shares, cost_price: values.cost_price, name: nameRef.current },
      })
    } else {
      addMutation.mutate({ ...values, name: nameRef.current })
    }
  }

  const columns: ColumnsType<Position> = [
    {
      title: '代码',
      dataIndex: 'code',
      width: 100,
      render: (code) => <Link to={`/stock/${code}`}>{code}</Link>,
    },
    { title: '名称', dataIndex: 'name', width: 120 },
    { title: '持仓', dataIndex: 'shares', width: 100, align: 'right', render: (v) => fmt(v, 0) },
    { title: '成本价', dataIndex: 'cost_price', width: 100, align: 'right', render: (v) => fmt(v) },
    { title: '现价', dataIndex: 'current_price', width: 100, align: 'right', render: (v) => fmt(v) },
    {
      title: '涨跌幅',
      dataIndex: 'change_pct',
      width: 100,
      align: 'right',
      render: (v) => <span style={{ color: colorByPct(v) }}>{fmtPct(v)}</span>,
    },
    { title: '市值', dataIndex: 'market_value', width: 120, align: 'right', render: (v) => fmt(v) },
    {
      title: '浮盈',
      dataIndex: 'profit',
      width: 110,
      align: 'right',
      render: (v) => <span style={{ color: colorByPct(v) }}>{fmt(v)}</span>,
    },
    {
      title: '浮盈率',
      dataIndex: 'profit_pct',
      width: 100,
      align: 'right',
      render: (v) => <span style={{ color: colorByPct(v) }}>{fmtPct(v)}</span>,
    },
    {
      title: '操作',
      width: 130,
      render: (_, row) => (
        <Space size="small">
          <Button size="small" onClick={() => ui.openEdit(row)}>编辑</Button>
          <Popconfirm title={`删除 ${row.code} 持仓？`} onConfirm={() => delMutation.mutate(row.id)}>
            <Button size="small" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <Space style={{ marginBottom: 16, justifyContent: 'space-between', width: '100%' }}>
        <Space>
          <Typography.Title level={4} style={{ margin: 0 }}>我的持仓</Typography.Title>
          {lastUpdated != null && (
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              更新于 {new Date(lastUpdated * 1000).toLocaleTimeString('zh-CN', { hour12: false })}
            </Typography.Text>
          )}
        </Space>
        <Button type="primary" onClick={() => ui.openCreate()}>添加持仓</Button>
      </Space>
      <Table
        rowKey="id"
        size="middle"
        loading={isLoading}
        dataSource={items}
        columns={columns}
        pagination={false}
      />
      <Modal
        title={ui.editing ? `编辑持仓 ${ui.editing.code}` : '添加持仓'}
        open={ui.modalOpen}
        onCancel={ui.close}
        onOk={handleOk}
        confirmLoading={addMutation.isPending || updateMutation.isPending}
        destroyOnHidden
      >
        <Form form={form} layout="vertical">
          <Form.Item
            name="code"
            label="股票代码"
            validateTrigger={['onChange', 'onBlur']}
            rules={[{ required: true, pattern: /^\d{6}$/, message: '6 位数字' }]}
          >
            <StockSearch
              disabled={!!ui.editing}
              onChange={(_code, name) => {
                if (name !== undefined) nameRef.current = name
              }}
            />
          </Form.Item>
          <Form.Item
            name="shares"
            label="持仓股数"
            rules={[{ required: true, message: '必填' }]}
          >
            <InputNumber min={1} step={100} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item
            name="cost_price"
            label="成本价"
            rules={[{ required: true, message: '必填' }]}
          >
            <InputNumber min={0.01} step={0.01} precision={2} style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
