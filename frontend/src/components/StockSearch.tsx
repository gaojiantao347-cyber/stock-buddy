import { Input } from 'antd'
import { useEffect, useRef, useState } from 'react'

import { fetchQuote } from '../api/quote'

interface Props {
  /** 受控值：股票代码。由 Form.Item 注入。 */
  value?: string
  /** 受控回调：(code, name?) — name 仅在后端返回后回填一次。 */
  onChange?: (code: string, name?: string) => void
  disabled?: boolean
}

/**
 * 受控股票代码输入：
 * - value/onChange 完全由父级（一般是 AntD Form.Item）驱动
 * - 输入满 6 位后异步去后端取名，回填到 addonAfter 显示
 * - 重复同一 code 不重复请求
 */
export default function StockSearch({ value, onChange, disabled }: Props) {
  const [name, setName] = useState<string>('')
  const lastFetchedRef = useRef<string>('')

  useEffect(() => {
    const code = value ?? ''
    if (code.length !== 6) {
      setName('')
      lastFetchedRef.current = ''
      return
    }
    if (lastFetchedRef.current === code) return
    lastFetchedRef.current = code
    let cancelled = false
    ;(async () => {
      try {
        const q = await fetchQuote(code)
        if (cancelled) return
        const n = q.name ?? ''
        setName(n)
        if (n) onChange?.(code, n)
      } catch {
        if (!cancelled) setName('')
      }
    })()
    return () => {
      cancelled = true
    }
    // 仅依赖 value，onChange 在父组件每次渲染都是新引用，加入依赖会导致无限请求
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [value])

  return (
    <Input
      value={value ?? ''}
      onChange={(e) => {
        const next = e.target.value.replace(/\D/g, '').slice(0, 6)
        onChange?.(next)
      }}
      placeholder="股票代码（6 位）"
      addonAfter={name || '—'}
      disabled={disabled}
      maxLength={6}
    />
  )
}
