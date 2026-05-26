"""止盈 Checker。"""
from __future__ import annotations

import json

from core.checkers.base import BaseChecker, register


@register
class StopProfitChecker(BaseChecker):
    rule_type = "stop_profit"

    def check(self, rule, quote, context):
        if quote.price is None:
            return False, None, None
        pos = context.get_position(rule.code)
        if not pos:
            return False, None, None
        params = json.loads(rule.params)
        threshold = float(params["pct"])  # 正数，如 10
        current_pct = (quote.price - pos.cost_price) / pos.cost_price * 100
        if current_pct >= threshold:
            return True, f"止盈触发：当前 {current_pct:+.2f}% (阈值 +{threshold:g}%)", current_pct
        return False, None, None
