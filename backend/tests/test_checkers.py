"""Checker 单元测试（pytest）。

每种 Checker ≥3 用例：触发 / 不触发 / 边界（或缺失依赖）。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# 让 pytest 直接在项目根跑：把 backend 加入 sys.path
_BACKEND = Path(__file__).resolve().parent.parent
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from core.checkers import CHECKERS, CheckContext  # noqa: E402
from schemas.kline import KlineDTO  # noqa: E402
from schemas.quote import QuoteDTO  # noqa: E402


class MockRule:
    """Checker 只读 .code / .params(JSON str) / .rule_type / .id，足够 mock。"""

    def __init__(self, code: str, params: dict, rule_type: str = "", rid: int = 1):
        self.code = code
        self.params = json.dumps(params)
        self.rule_type = rule_type
        self.id = rid


class MockPos:
    def __init__(self, code: str, shares: int, cost_price: float):
        self.code = code
        self.shares = shares
        self.cost_price = cost_price


@pytest.fixture
def ctx_with_pos():
    pos = MockPos("600519", 100, 1000.0)
    # 10 根 K 线，close 等差递增：990, 992, ..., 1008
    kl = [
        KlineDTO(date=f"2026-05-{i+1:02d}", open=990 + i, close=990 + i * 2, high=1010, low=985)
        for i in range(10)
    ]
    return CheckContext(positions=[pos], kline_cache={"600519": kl})


@pytest.fixture
def empty_ctx():
    return CheckContext(positions=[], kline_cache={})


# ============================================================
# stop_loss
# ============================================================
class TestStopLoss:
    def test_triggered(self, ctx_with_pos):
        rule = MockRule("600519", {"pct": -5}, "stop_loss")
        q = QuoteDTO(code="600519", price=940.0)  # -6%
        ok, msg = CHECKERS["stop_loss"].check(rule, q, ctx_with_pos)
        assert ok is True
        assert "止损" in msg
        assert "-6.00%" in msg

    def test_not_triggered(self, ctx_with_pos):
        rule = MockRule("600519", {"pct": -5}, "stop_loss")
        q = QuoteDTO(code="600519", price=970.0)  # -3%
        ok, _ = CHECKERS["stop_loss"].check(rule, q, ctx_with_pos)
        assert ok is False

    def test_boundary_exactly(self, ctx_with_pos):
        rule = MockRule("600519", {"pct": -5}, "stop_loss")
        q = QuoteDTO(code="600519", price=950.0)  # 正好 -5%
        ok, _ = CHECKERS["stop_loss"].check(rule, q, ctx_with_pos)
        assert ok is True  # <= 阈值触发

    def test_no_position(self, empty_ctx):
        rule = MockRule("600519", {"pct": -5}, "stop_loss")
        q = QuoteDTO(code="600519", price=900.0)
        ok, _ = CHECKERS["stop_loss"].check(rule, q, empty_ctx)
        assert ok is False


# ============================================================
# stop_profit
# ============================================================
class TestStopProfit:
    def test_triggered(self, ctx_with_pos):
        rule = MockRule("600519", {"pct": 10}, "stop_profit")
        q = QuoteDTO(code="600519", price=1120.0)  # +12%
        ok, msg = CHECKERS["stop_profit"].check(rule, q, ctx_with_pos)
        assert ok is True
        assert "止盈" in msg

    def test_not_triggered(self, ctx_with_pos):
        rule = MockRule("600519", {"pct": 10}, "stop_profit")
        q = QuoteDTO(code="600519", price=1050.0)  # +5%
        ok, _ = CHECKERS["stop_profit"].check(rule, q, ctx_with_pos)
        assert ok is False

    def test_boundary_exactly(self, ctx_with_pos):
        rule = MockRule("600519", {"pct": 10}, "stop_profit")
        q = QuoteDTO(code="600519", price=1100.0)  # 正好 +10%
        ok, _ = CHECKERS["stop_profit"].check(rule, q, ctx_with_pos)
        assert ok is True


# ============================================================
# price
# ============================================================
class TestPrice:
    def test_lt_triggered(self, empty_ctx):
        rule = MockRule("600519", {"op": "<", "price": 1650}, "price")
        q = QuoteDTO(code="600519", price=1290.5)
        ok, msg = CHECKERS["price"].check(rule, q, empty_ctx)
        assert ok is True
        assert "<" in msg

    def test_gt_not_triggered(self, empty_ctx):
        rule = MockRule("600519", {"op": ">", "price": 1500}, "price")
        q = QuoteDTO(code="600519", price=1290.5)
        ok, _ = CHECKERS["price"].check(rule, q, empty_ctx)
        assert ok is False

    def test_le_boundary(self, empty_ctx):
        rule = MockRule("600519", {"op": "<=", "price": 1290.5}, "price")
        q = QuoteDTO(code="600519", price=1290.5)
        ok, _ = CHECKERS["price"].check(rule, q, empty_ctx)
        assert ok is True

    def test_unknown_op(self, empty_ctx):
        rule = MockRule("600519", {"op": "!=", "price": 1500}, "price")
        q = QuoteDTO(code="600519", price=1290.5)
        ok, _ = CHECKERS["price"].check(rule, q, empty_ctx)
        assert ok is False  # 未知 op 不触发，安全兜底


# ============================================================
# ma
# ============================================================
class TestMa:
    @pytest.fixture
    def ctx_ma(self):
        # 5 根 K 线: close = [10, 10, 10, 10, 10]，MA5 = 10
        kl = [KlineDTO(date=f"d{i}", open=10, close=10, high=10, low=10) for i in range(5)]
        return CheckContext(positions=[], kline_cache={"600519": kl})

    def test_break_up_triggered(self, ctx_ma):
        # 上一根 close=10 <= MA=10，当前价 12 > 10 → 上穿
        rule = MockRule("600519", {"period": 5, "direction": "break_up"}, "ma")
        q = QuoteDTO(code="600519", price=12.0)
        ok, msg = CHECKERS["ma"].check(rule, q, ctx_ma)
        assert ok is True
        assert "上穿" in msg

    def test_break_down_not_triggered_when_above(self, ctx_ma):
        rule = MockRule("600519", {"period": 5, "direction": "break_down"}, "ma")
        q = QuoteDTO(code="600519", price=12.0)
        ok, _ = CHECKERS["ma"].check(rule, q, ctx_ma)
        assert ok is False

    def test_break_down_triggered(self):
        # K 线：倒数第二根 close=12 在 MA 之上，最后一根回归到 10；
        # 当前价 8 跌破 MA。 MA5 = (10+10+10+12+10)/5 = 10.4
        kl = (
            [KlineDTO(date=f"d{i}", open=10, close=10, high=10, low=10) for i in range(3)]
            + [KlineDTO(date="d3", open=12, close=12, high=12, low=12)]
            + [KlineDTO(date="d4", open=10, close=10, high=10, low=10)]
        )
        ctx = CheckContext(positions=[], kline_cache={"600519": kl})
        rule = MockRule("600519", {"period": 5, "direction": "break_down"}, "ma")
        q = QuoteDTO(code="600519", price=8.0)
        ok, _ = CHECKERS["ma"].check(rule, q, ctx)
        assert ok is True

    def test_insufficient_kline(self):
        rule = MockRule("600519", {"period": 5, "direction": "break_up"}, "ma")
        q = QuoteDTO(code="600519", price=12.0)
        ctx = CheckContext(positions=[], kline_cache={"600519": []})
        ok, _ = CHECKERS["ma"].check(rule, q, ctx)
        assert ok is False
