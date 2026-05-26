"""均线突破/跌破 Checker。

策略：用 K 线倒数第二根的 close 作为"上一位置"，与当前价 quote.price 对比 MA。
- break_up：prev_close <= MA  且  current > MA
- break_down：prev_close >= MA  且  current < MA
"""
from __future__ import annotations

import json

from core.checkers.base import BaseChecker, register


@register
class MaChecker(BaseChecker):
    rule_type = "ma"

    def check(self, rule, quote, context):
        if quote.price is None:
            return False, None, None
        params = json.loads(rule.params)
        period = int(params["period"])
        direction = params["direction"]

        ma = context.get_ma(rule.code, period)
        if ma is None:
            return False, None, None
        kl = context.kline_cache.get(rule.code)
        if not kl or len(kl) < 2:
            return False, None, None

        prev_close = kl[-2].close
        cur = quote.price

        if direction == "break_up" and prev_close <= ma < cur:
            return True, f"上穿 MA{period}：{prev_close:.2f}→{cur:.2f}（MA={ma:.2f}）", quote.change_pct
        if direction == "break_down" and prev_close >= ma > cur:
            return True, f"跌破 MA{period}：{prev_close:.2f}→{cur:.2f}（MA={ma:.2f}）", quote.change_pct
        return False, None, None
