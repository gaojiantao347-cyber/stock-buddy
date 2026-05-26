"""规则检查上下文：避免每个 Checker 重复查 DB / 算指标。"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from db.models import Position
    from schemas.kline import KlineDTO


class CheckContext:
    def __init__(
        self,
        positions: list["Position"],
        kline_cache: dict[str, list["KlineDTO"]] | None = None,
    ):
        self.positions = {p.code: p for p in positions}
        self.kline_cache: dict[str, list["KlineDTO"]] = kline_cache or {}

    def get_position(self, code: str):
        return self.positions.get(code)

    def get_ma(self, code: str, period: int) -> float | None:
        """简单均线：取最近 period 根 K 线收盘价的算术平均。"""
        kl = self.kline_cache.get(code)
        if not kl or len(kl) < period or period <= 0:
            return None
        closes = [k.close for k in kl[-period:]]
        return sum(closes) / period
