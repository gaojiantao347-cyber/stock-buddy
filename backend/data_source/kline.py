"""K 线封装：BaoStock（日/周/月/分钟）+ 新浪（1 分钟）。"""
from __future__ import annotations

import time
from datetime import datetime, timedelta

import akshare as ak
import baostock as bs

from core.market_clock import is_trading_now
from schemas.kline import KlineDTO
from utils.logger import logger

_KLINE_CACHE: dict[tuple[str, str, int], tuple[list[KlineDTO], float]] = {}
_KLINE_TTL_TRADING = 60
_KLINE_TTL_IDLE = 1800


def _to_bs_code(code: str) -> str:
    """6 位代码 → baostock 格式：sh.600000 / sz.000001"""
    if code.startswith(("60", "68")):
        return f"sh.{code}"
    return f"sz.{code}"


def _to_sina_code(code: str) -> str:
    """6 位代码 → 新浪格式：sh600000 / sz000001"""
    if code.startswith(("60", "68")):
        return f"sh{code}"
    return f"sz{code}"


def _bs_frequency(period: str) -> str:
    mapping = {
        "daily": "d", "weekly": "w", "monthly": "m",
        "m5": "5", "m15": "15", "m30": "30", "m60": "60",
    }
    return mapping.get(period, "d")


def _parse_rows(data: list[list[str]], is_minute: bool) -> list[KlineDTO]:
    out: list[KlineDTO] = []
    prev_close: float | None = None
    for row in data:
        try:
            if is_minute:
                ts = row[1]
                date_str = f"{ts[:4]}-{ts[4:6]}-{ts[6:8]} {ts[8:10]}:{ts[10:12]}:{ts[12:14]}"
                oi, hi, li, ci, vi, ai = 3, 4, 5, 6, 7, 8
            else:
                date_str = row[0]
                oi, hi, li, ci, vi, ai = 2, 3, 4, 5, 6, 7
            close = float(row[ci]) if row[ci] else 0
            change_pct = None
            if prev_close is not None and prev_close != 0:
                change_pct = round((close - prev_close) / prev_close * 100, 2)
            out.append(KlineDTO(
                date=date_str,
                open=float(row[oi]) if row[oi] else 0,
                close=close,
                high=float(row[hi]) if row[hi] else 0,
                low=float(row[li]) if row[li] else 0,
                volume=int(float(row[vi])) if row[vi] else None,
                turnover=float(row[ai]) if row[ai] else None,
                change_pct=change_pct,
            ))
            prev_close = close
        except (IndexError, ValueError) as e:
            logger.warning("[kline] 行解析失败: {}", e)
    return out


def _parse_sina_rows(df) -> list[KlineDTO]:
    out: list[KlineDTO] = []
    prev_close: float | None = None
    for _, row in df.iterrows():
        try:
            close = float(row["close"])
            change_pct = None
            if prev_close is not None and prev_close != 0:
                change_pct = round((close - prev_close) / prev_close * 100, 2)
            out.append(KlineDTO(
                date=str(row["day"]),
                open=float(row["open"]),
                close=close,
                high=float(row["high"]),
                low=float(row["low"]),
                volume=int(row["volume"]),
                turnover=float(row["amount"]),
                change_pct=change_pct,
            ))
            prev_close = close
        except (KeyError, ValueError) as e:
            logger.warning("[kline] 新浪行解析失败: {}", e)
    return out


def fetch_1m_kline_sina(code: str) -> list[KlineDTO]:
    """1 分钟 K 线（新浪），仅返回最新一个交易日。"""
    sina_code = _to_sina_code(code)
    try:
        df = ak.stock_zh_a_minute(symbol=sina_code, period="1")
    except Exception as e:
        logger.warning("[kline] 新浪 1 分钟线 {} 查询失败: {}", code, e)
        return []
    if df is None or df.empty:
        return []
    # 只保留最新一个交易日
    latest_date = df["day"].str[:10].max()
    df = df[df["day"].str[:10] == latest_date]
    return _parse_sina_rows(df)


def fetch_kline(code: str, period: str = "daily", days: int = 120) -> list[KlineDTO]:
    """日/周/月/分钟 K 线。m1 走新浪，其余走 BaoStock。TTL 缓存。"""
    if period == "m1":
        return fetch_1m_kline_sina(code)
    key = (code, period, days)
    ttl = _KLINE_TTL_TRADING if is_trading_now() else _KLINE_TTL_IDLE
    if key in _KLINE_CACHE:
        cached, ts = _KLINE_CACHE[key]
        if time.time() - ts < ttl:
            return cached

    bs.login()
    bs_code = _to_bs_code(code)
    freq = _bs_frequency(period)
    is_minute = period.startswith("m")

    end = datetime.now()
    start = end - timedelta(days=max(days, 10) * 2)

    if is_minute:
        fields = "date,time,code,open,high,low,close,volume,amount"
    else:
        fields = "date,code,open,high,low,close,volume,amount"

    rs = bs.query_history_k_data_plus(
        bs_code,
        fields,
        start_date=start.strftime("%Y-%m-%d"),
        end_date=end.strftime("%Y-%m-%d"),
        frequency=freq,
        adjustflag="2",
    )

    if rs.error_code != "0":
        logger.warning("[kline] {} {} 查询失败: {}", code, period, rs.error_msg)
        bs.logout()
        return []

    rows = []
    while rs.next():
        rows.append(rs.get_row_data())
    bs.logout()

    if not rows:
        return []

    result = _parse_rows(rows, is_minute)
    if not is_minute and len(result) > days:
        result = result[-days:]
    _KLINE_CACHE[key] = (result, time.time())
    return result


def fetch_daily_kline(code: str, days: int = 120) -> list[KlineDTO]:
    """日 K 便捷入口（向后兼容）。"""
    return fetch_kline(code, "daily", days)


def fetch_minute_kline(code: str, period: str = "5") -> list[KlineDTO]:
    """分钟 K 线。period: '1' / '5' / '15' / '30' / '60'。1 走新浪，其余走 BaoStock。"""
    return fetch_kline(code, f"m{period}", 0)
