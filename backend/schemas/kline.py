"""K 线 DTO。"""
from __future__ import annotations

from pydantic import BaseModel


class KlineDTO(BaseModel):
    date: str  # 日K: YYYY-MM-DD; 分钟K: YYYY-MM-DD HH:MM:SS
    open: float
    close: float
    high: float
    low: float
    volume: int | None = None
    turnover: float | None = None
    change_pct: float | None = None
