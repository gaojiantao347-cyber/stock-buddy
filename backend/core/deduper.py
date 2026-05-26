"""防重复推送：30 分钟窗口内同一规则不再触发，除非波动超过阈值。"""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from config import settings
from db.models import Alert


def is_recently_alerted(
    db: Session,
    rule_id: int,
    window_minutes: int | None = None,
    current_change_pct: float | None = None,
    retrigger_pct: float | None = None,
) -> bool:
    minutes = window_minutes if window_minutes is not None else settings.alert_dedup_minutes
    cutoff = datetime.now() - timedelta(minutes=minutes)
    last = db.scalar(
        select(Alert)
        .where(Alert.rule_id == rule_id, Alert.sent_at >= cutoff)
        .order_by(Alert.sent_at.desc())
        .limit(1)
    )
    if last is None:
        return False
    if current_change_pct is not None and retrigger_pct is not None and last.trigger_change_pct is not None:
        if abs(current_change_pct - last.trigger_change_pct) >= retrigger_pct:
            return False
    return True
