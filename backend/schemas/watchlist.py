"""自选股 API 数据契约。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class WatchlistCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=16)
    name: str | None = None


class WatchlistOut(BaseModel):
    id: int
    code: str
    name: str | None = None
    # 实时行情字段
    price: float | None = None
    change_pct: float | None = None
    volume: int | None = None
    turnover: float | None = None
    created_at: datetime
