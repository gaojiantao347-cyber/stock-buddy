import { Button, Drawer, Input, Popconfirm, Space, Switch, Table, Tag, Typography, message } from 'antd'
import type { ColumnsType } from 'antd/es/table'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'

import { fetchQuoteBatch } from '../api/quote'
import {
  addRule,
  deleteRule,
  listRules,
  toggleRule,
  updateRule,
  type Rule,
  type RuleCreate,
} from '../api/rule'
import RuleEditor, { describeRuleParams, isSupportedRuleType, ruleTypeLabels } from '../components/RuleEditor'

const fmtTime = (value: string) => new Date(value).toLocaleString('zh-CN')

export default function Rules() {
  const qc = useQueryClient()
  const [searchParams, setSearchParams] = useSearchParams()
  const codeFromUrl = searchParams.get('code') ?? ''
  const [filterCode, setFilterCode] = useState(codeFromUrl)
  const [drawerOpen, setDrawerOpen] = useState(false)
  const [editing, setEditing] = useState<Rule | null>(null)
  const [togglingId, setTogglingId] = useState<number | null>(null)

  useEffect(() => {
    setFilterCode(codeFromUrl)
  }, [codeFromUrl])

  const { data = [], isLoading } = useQuery({
    queryKey: ['rules', codeFromUrl],
    queryFn: () => listRules(codeFromUrl ? { code: codeFromUrl } : undefined),
  })

  const codes = useMemo(() => Array.from(new Set(data.map((item) => item.code))).sort(), [data])
  const { data: quotes = {} } = useQuery({
    queryKey: ['rule-quotes', codes.join(',')],
    queryFn: () => fetchQuoteBatch(codes),
    enabled: codes.length > 0,
  })

  const addMutation = useMutation({
    mutationFn: addRule,
    onSuccess: () => {
      message.success('规则已添加')
      qc.invalidateQueries({ queryKey: ['rules'] })
      closeDrawer()
    },
    onError: (e: Error) => message.error(e.message),
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, body }: { id: number; body: Omit<RuleCreate, 'code'> }) => updateRule(id, body),
    onSuccess: () => {
      message.success('规则已保存')
      qc.invalidateQueries({ queryKey: ['rules'] })
      closeDrawer()
    },
    onError: (e: Error) => message.error(e.message),
  })

  const toggleMutation = useMutation({
    mutationFn: toggleRule,
    onMutate: (id: number) => setTogglingId(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['rules'] })
    },
    onError: (e: Error) => message.error(e.message),
    onSettled: () => setTogglingId(null),
  })

  const delMutation = useMutation({
    mutationFn: deleteRule,
    onSuccess: () => {
      message.success('规则已删除')
      qc.invalidateQueries({ queryKey: ['rules'] })
    },
    onError: (e: Error) => message.error(e.message),
  })

  function applyFilter(nextCode = filterCode) {
    const code = nextCode.trim()
    if (code && !/^\d{6}$/.test(code)) {
      message.error('请输入 6 位股票代码')
      return
    }
    const next = new URLSearchParams(searchParams)
    if (code) next.set('code', code)
    else next.delete('code')
    setSearchParams(next)
  }

  function openCreate() {
    setEditing(null)
    setDrawerOpen(true)
  }

  function openEdit(rule: Rule) {
    setEditing(rule)
    setDrawerOpen(true)
  }

  function closeDrawer() {
    setDrawerOpen(false)
    setEditing(null)
  }

  function handleSubmit(payload: RuleCreate) {
    if (editing) {
      updateMutation.mutate({
        id: editing.id,
        body: {
          name: payload.name,
          rule_type: payload.rule_type,
          params: payload.params,
          enabled: payload.enabled,
          remark: payload.remark,
        },
      })
      return
    }
    addMutation.mutate(payload)
  }

  const columns: ColumnsType<Rule> = [
    {
      title: '代码',
      dataIndex: 'code',
      width: 100,
      render: (code) => <Link to={`/stock/${code}`}>{code}</Link>,
    },
    {
      title: '名称',
      dataIndex: 'code',
      width: 120,
      render: (code: string, row) => quotes[code]?.name ?? row.name ?? '—',
    },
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
      width: 180,
      render: (_, row) => describeRuleParams(row.rule_type, row.params),
    },
    {
      title: '启用',
      dataIndex: 'enabled',
      width: 90,
      render: (_, row) => (
        <Switch
          aria-label={`${row.code} 规则启用状态`}
          checked={row.enabled}
          loading={togglingId === row.id && toggleMutation.isPending}
          onChange={() => toggleMutation.mutate(row.id)}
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
      title: '更新时间',
      dataIndex: 'updated_at',
      width: 180,
      render: fmtTime,
    },
    {
      title: '操作',
      width: 130,
      fixed: 'right',
      render: (_, row) => (
        <Space size="small">
          <Button size="small" disabled={!isSupportedRuleType(row.rule_type)} onClick={() => openEdit(row)}>编辑</Button>
          <Popconfirm title={`删除 ${row.code} 规则？`} onConfirm={() => delMutation.mutate(row.id)}>
            <Button size="small" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  const submitting = addMutation.isPending || updateMutation.isPending

  return (
    <div>
      <Space style={{ marginBottom: 16, justifyContent: 'space-between', width: '100%' }} align="start">
        <Typography.Title level={4} style={{ margin: 0 }}>规则管理</Typography.Title>
        <Space.Compact>
          <Input
            value={filterCode}
            onChange={(e) => setFilterCode(e.target.value.replace(/\D/g, '').slice(0, 6))}
            onPressEnter={() => applyFilter()}
            placeholder="按股票代码筛选"
            maxLength={6}
            style={{ width: 180 }}
          />
          <Button onClick={() => applyFilter()}>筛选</Button>
          <Button
            disabled={!codeFromUrl && !filterCode}
            onClick={() => {
              setFilterCode('')
              applyFilter('')
            }}
          >
            清除
          </Button>
          <Button type="primary" onClick={openCreate}>新增规则</Button>
        </Space.Compact>
      </Space>

      <Table
        rowKey="id"
        size="middle"
        loading={isLoading}
        dataSource={data}
        columns={columns}
        scroll={{ x: 1100 }}
        pagination={{ pageSize: 20 }}
      />

      <Drawer
        title={editing ? `编辑规则 ${editing.code}` : '新增规则'}
        width={520}
        open={drawerOpen}
        onClose={closeDrawer}
        destroyOnHidden
      >
        <RuleEditor
          key={editing?.id ?? `create-${codeFromUrl || 'all'}`}
          initialValue={editing}
          defaultCode={codeFromUrl}
          submitting={submitting}
          onSubmit={handleSubmit}
          onCancel={closeDrawer}
        />
      </Drawer>
    </div>
  )
}
