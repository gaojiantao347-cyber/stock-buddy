"""触发记录 API（DEV §5.6）。"""
from __future__ import annotations

from datetime import datetime, time

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from api._response import success
from db.database import get_db
from db.models import Alert, Rule
from schemas.alert import AlertOut

router = APIRouter(prefix="/alerts", tags=["alerts"])


def _to_out(a: Alert, rule_type: str | None, rule_remark: str | None) -> dict:
    return AlertOut(
        id=a.id,
        rule_id=a.rule_id,
        code=a.code,
        trigger_price=a.trigger_price,
        trigger_change_pct=a.trigger_change_pct,
        message=a.message,
        sent_success=bool(a.sent_success),
        sent_at=a.sent_at,
        rule_type=rule_type,
        rule_remark=rule_remark,
    ).model_dump(mode="json")


@router.get("/today")
def alerts_today(db: Session = Depends(get_db)):
    today_start = datetime.combine(datetime.now().date(), time.min)
    rows = db.execute(
        select(Alert, Rule.rule_type, Rule.remark)
        .join(Rule, Alert.rule_id == Rule.id, isouter=True)
        .where(Alert.sent_at >= today_start)
        .order_by(Alert.sent_at.desc())
    ).all()
    return success([_to_out(a, rt, rm) for (a, rt, rm) in rows])


@router.get("")
def list_alerts(
    limit: int = Query(50, gt=0, le=500),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        select(Alert, Rule.rule_type, Rule.remark)
        .join(Rule, Alert.rule_id == Rule.id, isouter=True)
        .order_by(Alert.sent_at.desc())
        .limit(limit)
    ).all()
    return success([_to_out(a, rt, rm) for (a, rt, rm) in rows])
