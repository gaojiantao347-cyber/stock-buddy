"""A 股交易时间判断。

时区：naive 本地时间（项目统一约定，见 DEV §8 陷阱表）。
"""
from __future__ import annotations

from datetime import date, datetime, time

import pandas as pd
from akshare import tool_trade_date_hist_sina

_MORNING_OPEN = time(9, 30)
_MORNING_CLOSE = time(11, 30)
_AFTERNOON_OPEN = time(13, 0)
_AFTERNOON_CLOSE = time(15, 0)

_TRADE_DAYS: set[date] | None = None


def _ensure_trade_days() -> set[date]:
    global _TRADE_DAYS
    if _TRADE_DAYS is None:
        try:
            df = tool_trade_date_hist_sina()
            _TRADE_DAYS = set(df["trade_date"].tolist())
        except Exception:
            _TRADE_DAYS = set()
    return _TRADE_DAYS


def is_trading_day(d: date | None = None) -> bool:
    """是否交易日：基于 akshare 交易日历判断；获取失败时回退到周末判断。"""
    if d is None:
        d = datetime.now().date()
    trade_days = _ensure_trade_days()
    if trade_days:
        return d in trade_days
    return d.weekday() < 5


def is_trading_session(t: time | None = None) -> bool:
    """是否处于盘中时段（不判断日期）。"""
    if t is None:
        t = datetime.now().time()
    return (_MORNING_OPEN <= t <= _MORNING_CLOSE) or (_AFTERNOON_OPEN <= t <= _AFTERNOON_CLOSE)


def is_trading_now() -> bool:
    now = datetime.now()
    return is_trading_day(now.date()) and is_trading_session(now.time())
