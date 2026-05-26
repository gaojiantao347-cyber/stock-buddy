import { Button, Form, Modal, Popconfirm, Space, Table, Typography, message } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useRef } from 'react'
import { Link } from 'react-router-dom'

import { addWatchlist, deleteWatchlist, listWatchlist, type Watchlist } from '../api/watchlist'
import StockSearch from '../components/StockSearch'
import { useWatchlistStore } from '../stores/watchlist'

const fmt = (v: number | null, digits = 2) =>
  v == null ? '—' : v.toLocaleString('zh-CN', { minimumFractionDigits: digits, maximumFractionDigits: digits })

const fmtPct = (v: number | null) =>
  v == null ? '—' : `${v >= 0 ? '+' : ''}${v.toFixed(2)}%`

const colorByPct = (v: number | null) => (v == null ? undefined : v > 0 ? '#cf1322' : v < 0 ? '#3f8600' : undefined)

interface FormValues {
  code: string
}

export default function WatchlistView() {
  const qc = useQueryClient()
  const ui = useWatchlistStore()
  const [form] = Form.useForm<FormValues>()
  const nameRef = useRef<string | undefined>(undefined)

  const { data, isLoading } = useQuery({
    queryKey: ['watchlist'],
    queryFn: listWatchlist,
    refetchInterval: 10_000,
  })

  const items = data?.items ?? []
  const lastUpdated = data?.last_updated

  const addMutation = useMutation({
    mutationFn: addWatchlist,
    onSuccess: () => {
      message.success('已加入自选')
      qc.invalidateQueries({ queryKey: ['watchlist'] })
      ui.close()
      form.resetFields()
      nameRef.current = undefined
    },
    onError: (e: Error) => message.error(e.message),
  })

  const delMutation = useMutation({
    mutationFn: deleteWatchlist,
    onSuccess: () => {
      message.success('已删除')
      qc.invalidateQueries({ queryKey: ['watchlist'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  async function handleOk() {
    const values = await form.validateFields()
    addMutation.mutate({ code: values.code, name: nameRef.current })
  }

  const columns: ColumnsType<Watchlist> = [
    {
      title: '代码',
      dataIndex: 'code',
      width: 100,
      render: (code) => <Link to={`/stock/${code}`}>{code}</Link>,
    },
    { title: '名称', dataIndex: 'name', width: 120 },
    { title: '现价', dataIndex: 'price', width: 100, align: 'right', render: (v) => fmt(v) },
    {
      title: '涨跌幅',
      dataIndex: 'change_pct',
      width: 100,
      align: 'right',
      render: (v) => <span style={{ color: colorByPct(v) }}>{fmtPct(v)}</span>,
    },
    { title: '成交额', dataIndex: 'turnover', width: 140, align: 'right', render: (v) => v == null ? '—' : `${(v / 1e8).toFixed(2)} 亿` },
    {
      title: '操作',
      width: 100,
      render: (_, row) => (
        <Popconfirm title={`删除 ${row.code} 自选？`} onConfirm={() => delMutation.mutate(row.id)}>
          <Button size="small" danger>删除</Button>
        </Popconfirm>
      ),
    },
  ]

  return (
    <div>
      <Space style={{ marginBottom: 16, justifyContent: 'space-between', width: '100%' }}>
        <Space>
          <Typography.Title level={4} style={{ margin: 0 }}>自选股</Typography.Title>
          {lastUpdated != null && (
            <Typography.Text type="secondary" style={{ fontSize: 12 }}>
              更新于 {new Date(lastUpdated * 1000).toLocaleTimeString('zh-CN', { hour12: false })}
            </Typography.Text>
          )}
        </Space>
        <Button type="primary" onClick={ui.open}>加自选</Button>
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
        title="加入自选"
        open={ui.modalOpen}
        onCancel={ui.close}
        onOk={handleOk}
        confirmLoading={addMutation.isPending}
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
              onChange={(_code, name) => {
                if (name !== undefined) nameRef.current = name
              }}
            />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}
