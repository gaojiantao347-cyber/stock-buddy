"""持仓 API 数据契约。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class PositionCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=16)
    name: str | None = None
    shares: int = Field(..., gt=0)
    cost_price: float = Field(..., gt=0)


class PositionUpdate(BaseModel):
    name: str | None = None
    shares: int | None = Field(default=None, gt=0)
    cost_price: float | None = Field(default=None, gt=0)


class PositionOut(BaseModel):
    id: int
    code: str
    name: str | None = None
    shares: int
    cost_price: float
    # 实时盈亏（行情缺失时为 None）
    current_price: float | None = None
    market_value: float | None = None
    profit: float | None = None
    profit_pct: float | None = None
    change_pct: float | None = None  # 今日涨跌幅 %
    day_profit: float | None = None  # 今日盈亏 = (price - prev_close) * shares
    created_at: datetime
    updated_at: datetime


class PositionSummary(BaseModel):
    total_cost: float
    total_market_value: float
    total_profit: float
    total_profit_pct: float
    day_profit: float
    position_count: int
