"""触发记录 DTO。"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class AlertOut(BaseModel):
    id: int
    rule_id: int
    code: str
    trigger_price: float | None = None
    trigger_change_pct: float | None = None
    message: str | None = None
    sent_success: bool
    sent_at: datetime
    rule_type: str | None = None
    rule_remark: str | None = None
