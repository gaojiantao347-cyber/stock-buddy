"""自选股 API（DEV §5.3）。"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from api._response import fail, success
from data_source.quote import get_cached_quotes
from db.database import get_db
from db.models import Watchlist
from schemas.quote import QuoteDTO
from schemas.watchlist import WatchlistCreate, WatchlistOut

router = APIRouter(prefix="/watchlist", tags=["watchlist"])


def _enrich(w: Watchlist, q: QuoteDTO | None) -> WatchlistOut:
    return WatchlistOut(
        id=w.id,
        code=w.code,
        name=(q.name if q and q.name else w.name),
        price=q.price if q else None,
        change_pct=q.change_pct if q else None,
        volume=q.volume if q else None,
        turnover=q.turnover if q else None,
        created_at=w.created_at,
    )


def _resolve() -> tuple[dict[str, QuoteDTO], float]:
    quotes, ts = get_cached_quotes()
    return quotes, ts if quotes else 0.0


@router.get("")
def list_watchlist(db: Session = Depends(get_db)):
    items = list(db.scalars(select(Watchlist).order_by(Watchlist.created_at.desc())))
    quotes, ts = get_cached_quotes()
    out = [_enrich(w, quotes.get(w.code)).model_dump(mode="json") for w in items]
    return success({"items": out, "last_updated": ts if quotes else None})


@router.post("")
def add_watchlist(payload: WatchlistCreate, db: Session = Depends(get_db)):
    code = payload.code.strip()
    w = Watchlist(code=code, name=payload.name)
    db.add(w)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return fail(4001, "该股票已在自选中")
    db.refresh(w)
    quotes, _ts = get_cached_quotes()
    return success(_enrich(w, quotes.get(w.code)).model_dump(mode="json"))


@router.delete("/{wid}")
def delete_watchlist(wid: int, db: Session = Depends(get_db)):
    w = db.get(Watchlist, wid)
    if not w:
        return fail(4004, "自选不存在")
    db.delete(w)
    db.commit()
    return success({"id": wid})
