"""行情 API（DEV §5.5）：实时 / 批量 / K线 / 基本面。"""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, Query

from api._response import fail, success
from core.market_clock import is_trading_now
from data_source.fundamental import fetch_individual_info
from data_source.kline import fetch_kline, fetch_minute_kline
from data_source.quote import fetch_spot, get_cached_quotes

router = APIRouter(prefix="/quote", tags=["quote"])


@router.get("/status")
def quote_status():
    return success({"is_trading": is_trading_now()})


@router.get("/batch")
def quote_batch(codes: str = Query(..., description="逗号分隔的股票代码")):
    code_list = [c.strip() for c in codes.split(",") if c.strip()]
    if not code_list:
        return fail(4002, "codes 不能为空")
    quotes, ts = get_cached_quotes()
    data = {c: (quotes[c].model_dump() if c in quotes else None) for c in code_list}
    return success({"data": data, "last_updated": ts if quotes else None})


@router.get("/{code}")
def quote_one(code: str):
    q = fetch_spot(code)
    if not q:
        return fail(4004, "行情不存在")
    return success(q.model_dump())


@router.get("/{code}/kline")
async def quote_kline(
    code: str,
    period: str = Query("daily", pattern="^(daily|weekly|monthly|m1|m5|m15|m30|m60)$"),
    days: int = Query(120, ge=0, le=1000),
):
    if period.startswith("m"):
        kl = await asyncio.to_thread(fetch_minute_kline, code, period.lstrip("m"))
    else:
        kl = await asyncio.to_thread(fetch_kline, code, period, days)
    return success([k.model_dump() for k in kl])


@router.get("/{code}/fundamental")
async def quote_fundamental(code: str):
    info = await asyncio.to_thread(fetch_individual_info, code)
    return success(info)
