"""持仓 API（DEV §5.2）。"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from api._response import fail, success
from data_source.quote import get_cached_quotes
from db.database import get_db
from db.models import Position, Rule
from schemas.position import PositionCreate, PositionOut, PositionSummary, PositionUpdate
from schemas.quote import QuoteDTO

router = APIRouter(prefix="/positions", tags=["positions"])


def _enrich(p: Position, q: QuoteDTO | None) -> PositionOut:
    current_price = q.price if q else None
    market_value = current_price * p.shares if current_price is not None else None
    profit = (current_price - p.cost_price) * p.shares if current_price is not None else None
    profit_pct = (
        (current_price - p.cost_price) / p.cost_price * 100 if current_price is not None else None
    )
    day_profit = (
        (current_price - q.prev_close) * p.shares
        if current_price is not None and q and q.prev_close
        else None
    )
    return PositionOut(
        id=p.id,
        code=p.code,
        name=(q.name if q and q.name else p.name),
        shares=p.shares,
        cost_price=p.cost_price,
        current_price=current_price,
        market_value=market_value,
        profit=profit,
        profit_pct=profit_pct,
        change_pct=q.change_pct if q else None,
        day_profit=day_profit,
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


@router.get("/summary")
def position_summary(db: Session = Depends(get_db)):
    positions = list(db.scalars(select(Position)))
    if not positions:
        return success(
            PositionSummary(
                total_cost=0,
                total_market_value=0,
                total_profit=0,
                total_profit_pct=0,
                day_profit=0,
                position_count=0,
            ).model_dump()
        )
    quotes, _ts = get_cached_quotes()
    total_cost = sum(p.cost_price * p.shares for p in positions)
    total_mv = 0.0
    day_profit = 0.0
    for p in positions:
        q = quotes.get(p.code)
        if q and q.price:
            total_mv += q.price * p.shares
            if q.prev_close:
                day_profit += (q.price - q.prev_close) * p.shares
    total_profit = total_mv - total_cost if total_mv else 0.0
    profit_pct = (total_profit / total_cost * 100) if total_cost else 0.0
    return success(
        PositionSummary(
            total_cost=total_cost,
            total_market_value=total_mv,
            total_profit=total_profit,
            total_profit_pct=profit_pct,
            day_profit=day_profit,
            position_count=len(positions),
        ).model_dump()
    )


@router.get("")
def list_positions(db: Session = Depends(get_db)):
    positions = list(db.scalars(select(Position).order_by(Position.created_at.desc())))
    quotes, ts = get_cached_quotes()
    items = [_enrich(p, quotes.get(p.code)).model_dump(mode="json") for p in positions]
    return success({"items": items, "last_updated": ts if quotes else None})


@router.post("")
def add_position(payload: PositionCreate, db: Session = Depends(get_db)):
    p = Position(
        code=payload.code.strip(),
        name=payload.name,
        shares=payload.shares,
        cost_price=payload.cost_price,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    quotes, _ts = get_cached_quotes()
    return success(_enrich(p, quotes.get(p.code)).model_dump(mode="json"))


@router.put("/{pid}")
def update_position(pid: int, payload: PositionUpdate, db: Session = Depends(get_db)):
    p = db.get(Position, pid)
    if not p:
        return fail(4004, "持仓不存在")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    quotes, _ts = get_cached_quotes()
    return success(_enrich(p, quotes.get(p.code)).model_dump(mode="json"))


@router.delete("/{pid}")
def delete_position(pid: int, db: Session = Depends(get_db)):
    p = db.get(Position, pid)
    if not p:
        return fail(4004, "持仓不存在")
    code = p.code
    db.delete(p)
    rules = list(db.scalars(
        select(Rule).where(
            Rule.code == code,
            Rule.rule_type.in_(["price", "ma"]),
            Rule.enabled == 1,
        )
    ))
    for r in rules:
        r.enabled = 0
    db.commit()
    return success({"id": pid, "disabled_rules": len(rules)})
