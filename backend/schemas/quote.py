"""行情 DTO。"""
from __future__ import annotations

from pydantic import BaseModel


class QuoteDTO(BaseModel):
    code: str
    name: str | None = None
    price: float | None = None
    change_pct: float | None = None
    change: float | None = None
    volume: int | None = None
    turnover: float | None = None
    open: float | None = None
    high: float | None = None
    low: float | None = None
    prev_close: float | None = None
    volume_ratio: float | None = None
    turnover_rate: float | None = None
    amplitude: float | None = None
    pe: float | None = None
    pb: float | None = None
    market_cap: float | None = None
    circulating_market_cap: float | None = None
