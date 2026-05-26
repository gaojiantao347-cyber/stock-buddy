"""价格点位 Checker。"""
from __future__ import annotations

import json
import operator

from core.checkers.base import BaseChecker, register

_OPS = {
    "<": operator.lt,
    ">": operator.gt,
    "<=": operator.le,
    ">=": operator.ge,
}


@register
class PriceChecker(BaseChecker):
    rule_type = "price"

    def check(self, rule, quote, context):
        if quote.price is None:
            return False, None, None
        params = json.loads(rule.params)
        op = params["op"]
        target = float(params["price"])
        cmp = _OPS.get(op)
        if cmp is None:
            return False, None, None
        if cmp(quote.price, target):
            return True, f"价格触发：{quote.price:g} {op} {target:g}", quote.change_pct
        return False, None, None
