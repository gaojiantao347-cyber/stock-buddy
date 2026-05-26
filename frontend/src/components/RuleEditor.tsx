import { Button, Form, Input, InputNumber, Select, Space, Switch } from 'antd'
import { useEffect, useRef } from 'react'

import type { MaDirection, PriceOp, Rule, RuleCreate, RuleType } from '../api/rule'
import StockSearch from './StockSearch'

export const ruleTypeLabels: Record<RuleType, string> = {
  stop_loss: '止损',
  stop_profit: '止盈',
  price: '价格点位',
  ma: '均线突破/跌破',
}

const ruleTypeOptions = Object.entries(ruleTypeLabels).map(([value, label]) => ({ value, label }))

const priceOpOptions: Array<{ value: PriceOp; label: string }> = [
  { value: '>', label: '高于' },
  { value: '>=', label: '高于或等于' },
  { value: '<', label: '低于' },
  { value: '<=', label: '低于或等于' },
]

const maDirectionOptions: Array<{ value: MaDirection; label: string }> = [
  { value: 'break_up', label: '向上突破' },
  { value: 'break_down', label: '向下跌破' },
]

interface FormValues {
  code: string
  rule_type: RuleType
  enabled: boolean
  remark?: string
  stop_loss_pct?: number
  stop_loss_retrigger_pct?: number
  stop_profit_pct?: number
  stop_profit_retrigger_pct?: number
  price_op?: PriceOp
  price_price?: number
  ma_period?: number
  ma_direction?: MaDirection
}

interface Props {
  initialValue?: Rule | null
  defaultCode?: string
  submitting?: boolean
  onSubmit: (payload: RuleCreate) => void
  onCancel: () => void
}

export function isSupportedRuleType(value: string): value is RuleType {
  return value in ruleTypeLabels
}

const num = (params: Record<string, unknown>, key: string) => {
  const value = params[key]
  if (typeof value === 'number') return value
  if (typeof value === 'string' && value.trim()) return Number(value)
  return undefined
}

const str = <T extends string>(params: Record<string, unknown>, key: string) => {
  const value = params[key]
  return typeof value === 'string' ? value as T : undefined
}

export function describeRuleParams(ruleType: string, params: Record<string, unknown>) {
  const retrigger = num(params, 'retrigger_pct')
  const retriggerText = retrigger != null ? ` | 二次波动 ${retrigger}%` : ''
  if (ruleType === 'stop_loss') return `浮亏达到 ${num(params, 'pct') ?? '—'}%${retriggerText}`
  if (ruleType === 'stop_profit') return `浮盈达到 +${num(params, 'pct') ?? '—'}%${retriggerText}`
  if (ruleType === 'price') {
    const op = str<PriceOp>(params, 'op') ?? '—'
    return `现价 ${op} ${num(params, 'price') ?? '—'}`
  }
  if (ruleType === 'ma') {
    const direction = str<MaDirection>(params, 'direction') === 'break_up' ? '向上突破' : '向下跌破'
    return `MA${num(params, 'period') ?? '—'} ${direction}`
  }
  return JSON.stringify(params)
}

function valuesFromRule(rule: Rule): FormValues {
  const params = rule.params ?? {}
  const ruleType = isSupportedRuleType(rule.rule_type) ? rule.rule_type : 'price'
  return {
    code: rule.code,
    rule_type: ruleType,
    enabled: rule.enabled,
    remark: rule.remark ?? undefined,
    stop_loss_pct: num(params, 'pct'),
    stop_loss_retrigger_pct: num(params, 'retrigger_pct'),
    stop_profit_pct: num(params, 'pct'),
    stop_profit_retrigger_pct: num(params, 'retrigger_pct'),
    price_op: str<PriceOp>(params, 'op') ?? '>=',
    price_price: num(params, 'price'),
    ma_period: num(params, 'period') ?? 5,
    ma_direction: str<MaDirection>(params, 'direction') ?? 'break_up',
  }
}

export default function RuleEditor({ initialValue, defaultCode, submitting, onSubmit, onCancel }: Props) {
  const [form] = Form.useForm<FormValues>()
  const nameRef = useRef<string | undefined>(undefined)
  const ruleType = Form.useWatch('rule_type', form)

  useEffect(() => {
    form.resetFields()
    nameRef.current = initialValue?.name ?? undefined
    form.setFieldsValue(
      initialValue
        ? valuesFromRule(initialValue)
        : {
            code: defaultCode ?? '',
            rule_type: 'price',
            enabled: true,
            price_op: '>=',
            ma_period: 5,
            ma_direction: 'break_up',
          },
    )
  }, [defaultCode, form, initialValue])

  function handleFinish(values: FormValues) {
    let params: Record<string, unknown>
    if (values.rule_type === 'stop_loss') {
      params = { pct: values.stop_loss_pct }
      if (values.stop_loss_retrigger_pct != null) params.retrigger_pct = values.stop_loss_retrigger_pct
    } else if (values.rule_type === 'stop_profit') {
      params = { pct: values.stop_profit_pct }
      if (values.stop_profit_retrigger_pct != null) params.retrigger_pct = values.stop_profit_retrigger_pct
    } else if (values.rule_type === 'price') params = { op: values.price_op, price: values.price_price }
    else params = { period: values.ma_period, direction: values.ma_direction }

    onSubmit({
      code: values.code,
      name: nameRef.current ?? null,
      rule_type: values.rule_type,
      enabled: values.enabled,
      remark: values.remark?.trim() || null,
      params,
    })
  }

  return (
    <Form form={form} layout="vertical" onFinish={handleFinish} disabled={submitting}>
      <Form.Item
        name="code"
        label="股票代码"
        validateTrigger={['onChange', 'onBlur']}
        rules={[{ required: true, pattern: /^\d{6}$/, message: '请输入 6 位股票代码' }]}
      >
        <StockSearch
          disabled={!!initialValue}
          onChange={(_code, name) => {
            nameRef.current = name ?? undefined
          }}
        />
      </Form.Item>

      <Form.Item name="rule_type" label="规则类型" rules={[{ required: true, message: '请选择规则类型' }]}>
        <Select options={ruleTypeOptions} disabled={!!initialValue && !isSupportedRuleType(initialValue.rule_type)} />
      </Form.Item>

      {ruleType === 'stop_loss' && (
        <>
          <Form.Item name="stop_loss_pct" label="止损比例（%）" rules={[{ required: true, message: '请输入止损比例' }]}>
            <InputNumber min={-100} max={-0.01} step={0.1} precision={2} placeholder="如 -5" style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="stop_loss_retrigger_pct" label="二次触发波动阈值（%）" tooltip="30 分钟内波动超过此值才再次推送，留空则 30 分钟内不重复推">
            <InputNumber min={0} step={0.1} precision={1} placeholder="可选，如 0.5" style={{ width: '100%' }} />
          </Form.Item>
        </>
      )}

      {ruleType === 'stop_profit' && (
        <>
          <Form.Item name="stop_profit_pct" label="止盈比例（%）" rules={[{ required: true, message: '请输入止盈比例' }]}>
            <InputNumber min={0.01} step={0.1} precision={2} placeholder="如 10" style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="stop_profit_retrigger_pct" label="二次触发波动阈值（%）" tooltip="30 分钟内波动超过此值才再次推送，留空则 30 分钟内不重复推">
            <InputNumber min={0} step={0.1} precision={1} placeholder="可选，如 0.5" style={{ width: '100%' }} />
          </Form.Item>
        </>
      )}

      {ruleType === 'price' && (
        <>
          <Form.Item name="price_op" label="价格条件" rules={[{ required: true, message: '请选择价格条件' }]}>
            <Select options={priceOpOptions} />
          </Form.Item>
          <Form.Item name="price_price" label="触发价格" rules={[{ required: true, message: '请输入触发价格' }]}>
            <InputNumber min={0.01} step={0.01} precision={2} style={{ width: '100%' }} />
          </Form.Item>
        </>
      )}

      {ruleType === 'ma' && (
        <>
          <Form.Item name="ma_period" label="均线周期" rules={[{ required: true, message: '请输入均线周期' }]}>
            <InputNumber min={1} step={1} precision={0} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="ma_direction" label="触发方向" rules={[{ required: true, message: '请选择触发方向' }]}>
            <Select options={maDirectionOptions} />
          </Form.Item>
        </>
      )}

      <Form.Item name="enabled" label="启用状态" valuePropName="checked">
        <Switch checkedChildren="启用" unCheckedChildren="禁用" />
      </Form.Item>

      <Form.Item name="remark" label="备注">
        <Input.TextArea rows={3} maxLength={200} showCount placeholder="可选" />
      </Form.Item>

      <Space style={{ justifyContent: 'flex-end', width: '100%' }}>
        <Button onClick={onCancel}>取消</Button>
        <Button type="primary" htmlType="submit" loading={submitting}>保存</Button>
      </Space>
    </Form>
  )
}
