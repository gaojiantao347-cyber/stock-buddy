"""实时行情封装。

热缓存：仅覆盖自选+持仓+规则中的股票，定时高频刷新。
全量缓存：全部 A 股，按需低频拉取（分批）。
数据源优先级：腾讯 qt.gtimg.cn → 新浪 hq.sinajs.cn → 东方财富（兜底）
"""
from __future__ import annotations

import math
import re
import sys
import time

import requests
import urllib3

from schemas.quote import QuoteDTO
from utils.logger import logger

# Python 3.10+ Windows SSL 兼容
if sys.version_info >= (3, 10):
    requests.packages.urllib3.util.ssl_.DEFAULT_CIPHERS = "ALL:@SECLEVEL=1"
urllib3.disable_warnings()

# ========== 缓存 ==========
_HOT_CACHE: dict[str, QuoteDTO] = {}
_HOT_CACHE_TS: float = 0.0
_FULL_CACHE: dict[str, QuoteDTO] = {}
_FULL_CACHE_TS: float = 0.0
_ALL_CODES_CACHE: list[str] = []
_ALL_CODES_CACHE_TS: float = 0.0
_ALL_CODES_TTL = 86400  # 全 A 股代码列表 1 天刷新

# ========== 工具函数 ==========

def _safe_float(v) -> float | None:
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return f


def _safe_int(v) -> int | None:
    f = _safe_float(v)
    return int(f) if f is not None else None


def _normalize_code(value) -> str:
    code = str(value or "").strip()
    if len(code) > 6 and code[-6:].isdigit():
        return code[-6:]
    return code


def _market_prefix(code: str) -> str:
    """6 位代码 → sh / sz 前缀。"""
    c = _normalize_code(code)
    if c.startswith(("6", "9", "5")):
        return "sh"
    return "sz"


# ========== 数据源 1：腾讯 qt.gtimg.cn（主源） ==========
TENCENT_URL = "https://qt.gtimg.cn/q={symbols}"
TENCENT_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}
TENCENT_BATCH_SIZE = 50

_TENCENT_LINE_RE = re.compile(r'v_([a-z]+\d+)="([^"]*)";')


def _to_tencent_symbol(code: str) -> str:
    return f"{_market_prefix(code)}{_normalize_code(code)}"


def _parse_tencent_text(text: str) -> dict[str, QuoteDTO]:
    """腾讯 qt.gtimg.cn 返回的多行 ~ 分隔文本。"""
    result: dict[str, QuoteDTO] = {}
    for symbol, raw in _TENCENT_LINE_RE.findall(text):
        if not raw:
            continue
        parts = raw.split("~")
        if len(parts) < 47:
            continue
        code = _normalize_code(parts[2])
        if not code:
            continue
        try:
            turnover_wy = _safe_float(parts[37])  # 万元
            float_mcap_yi = _safe_float(parts[44])  # 亿元（流通市值）
            mcap_yi = _safe_float(parts[45])  # 亿元（总市值）
            result[code] = QuoteDTO(
                code=code,
                name=parts[1] or None,
                price=_safe_float(parts[3]),
                prev_close=_safe_float(parts[4]),
                open=_safe_float(parts[5]),
                volume=_safe_int(parts[6]),  # 手
                change=_safe_float(parts[31]),
                change_pct=_safe_float(parts[32]),
                high=_safe_float(parts[33]),
                low=_safe_float(parts[34]),
                turnover=turnover_wy * 10000 if turnover_wy is not None else None,
                turnover_rate=_safe_float(parts[38]),
                pe=_safe_float(parts[39]),
                amplitude=_safe_float(parts[43]),
                circulating_market_cap=float_mcap_yi * 100000000 if float_mcap_yi is not None else None,
                market_cap=mcap_yi * 100000000 if mcap_yi is not None else None,
                pb=_safe_float(parts[46]),
                volume_ratio=_safe_float(parts[49]) if len(parts) > 49 else None,
            )
        except (IndexError, ValueError) as e:
            logger.warning("[quote] 腾讯解析失败 {}: {}", symbol, e)
    return result


def _fetch_quotes_tencent(codes: list[str]) -> dict[str, QuoteDTO]:
    result: dict[str, QuoteDTO] = {}
    for i in range(0, len(codes), TENCENT_BATCH_SIZE):
        batch = codes[i:i + TENCENT_BATCH_SIZE]
        symbols = ",".join(_to_tencent_symbol(c) for c in batch)
        resp = requests.get(
            TENCENT_URL.format(symbols=symbols),
            headers=TENCENT_HEADERS,
            timeout=10,
        )
        resp.raise_for_status()
        resp.encoding = "gbk"
        result.update(_parse_tencent_text(resp.text))
    return result


# ========== 数据源 2：新浪 hq.sinajs.cn（备源） ==========
SINA_URL = "https://hq.sinajs.cn/list={symbols}"
SINA_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://finance.sina.com.cn/",
}
SINA_BATCH_SIZE = 80

_SINA_LINE_RE = re.compile(r'var hq_str_([a-z]+\d+)="([^"]*)";')


def _to_sina_symbol(code: str) -> str:
    return f"{_market_prefix(code)}{_normalize_code(code)}"


def _parse_sina_text(text: str) -> dict[str, QuoteDTO]:
    """新浪 hq.sinajs.cn 返回的多行 , 分隔文本。"""
    result: dict[str, QuoteDTO] = {}
    for symbol, raw in _SINA_LINE_RE.findall(text):
        if not raw:
            continue
        parts = raw.split(",")
        if len(parts) < 10:
            continue
        try:
            code = _normalize_code(symbol[2:])
            open_p = _safe_float(parts[1])
            prev_close = _safe_float(parts[2])
            price = _safe_float(parts[3])
            high = _safe_float(parts[4])
            low = _safe_float(parts[5])
            volume_shares = _safe_int(parts[8])  # 股
            turnover = _safe_float(parts[9])  # 元
            change = None
            change_pct = None
            if price is not None and prev_close:
                change = round(price - prev_close, 2)
                change_pct = round(change / prev_close * 100, 2)
            amplitude = None
            if high is not None and low is not None and prev_close:
                amplitude = round((high - low) / prev_close * 100, 2)
            result[code] = QuoteDTO(
                code=code,
                name=parts[0] or None,
                price=price,
                prev_close=prev_close,
                open=open_p,
                high=high,
                low=low,
                volume=volume_shares // 100 if volume_shares else None,  # 股→手
                turnover=turnover,
                change=change,
                change_pct=change_pct,
                amplitude=amplitude,
            )
        except (IndexError, ValueError) as e:
            logger.warning("[quote] 新浪解析失败 {}: {}", symbol, e)
    return result


def _fetch_quotes_sina(codes: list[str]) -> dict[str, QuoteDTO]:
    result: dict[str, QuoteDTO] = {}
    for i in range(0, len(codes), SINA_BATCH_SIZE):
        batch = codes[i:i + SINA_BATCH_SIZE]
        symbols = ",".join(_to_sina_symbol(c) for c in batch)
        resp = requests.get(
            SINA_URL.format(symbols=symbols),
            headers=SINA_HEADERS,
            timeout=10,
        )
        resp.raise_for_status()
        resp.encoding = "gbk"
        result.update(_parse_sina_text(resp.text))
    return result


# ========== 数据源 3：东方财富（兜底） ==========
EM_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://quote.eastmoney.com/",
}

EM_QUOTE_FIELDS = {
    "f2": "最新价", "f3": "涨跌幅", "f4": "涨跌额", "f5": "成交量",
    "f6": "成交额", "f8": "换手率", "f9": "市盈率-动态", "f10": "量比",
    "f12": "代码", "f14": "名称", "f15": "最高", "f16": "最低",
    "f17": "今开", "f18": "昨收", "f20": "总市值", "f21": "流通市值",
    "f23": "市净率", "f50": "振幅",
}
EM_FIELDS_STR = ",".join(EM_QUOTE_FIELDS.keys())
EM_FS_FULL = "m:0+t:6,m:0+t:80,m:1+t:2,m:1+t:23,m:0+t:81+s:2048"


def _get_secid(code: str) -> str:
    c = _normalize_code(code)
    return f"1.{c}" if c.startswith(("6", "9")) else f"0.{c}"


def _parse_em_row(row: dict) -> QuoteDTO | None:
    code = _normalize_code(row.get("f12"))
    if not code:
        return None
    return QuoteDTO(
        code=code,
        name=row.get("f14"),
        price=_safe_float(row.get("f2")),
        change_pct=_safe_float(row.get("f3")),
        change=_safe_float(row.get("f4")),
        volume=_safe_int(row.get("f5")),
        turnover=_safe_float(row.get("f6")),
        turnover_rate=_safe_float(row.get("f8")),
        pe=_safe_float(row.get("f9")),
        volume_ratio=_safe_float(row.get("f10")),
        high=_safe_float(row.get("f15")),
        low=_safe_float(row.get("f16")),
        open=_safe_float(row.get("f17")),
        prev_close=_safe_float(row.get("f18")),
        market_cap=_safe_float(row.get("f20")),
        circulating_market_cap=_safe_float(row.get("f21")),
        pb=_safe_float(row.get("f23")),
        amplitude=_safe_float(row.get("f50")),
    )


def _parse_em_rows(rows: list[dict]) -> dict[str, QuoteDTO]:
    result: dict[str, QuoteDTO] = {}
    for row in (rows or []):
        dto = _parse_em_row(row)
        if dto and dto.code:
            result[dto.code] = dto
    return result


def _fetch_quotes_eastmoney(codes: list[str]) -> dict[str, QuoteDTO]:
    secids = [_get_secid(c) for c in codes]
    resp = requests.get(
        "https://push2.eastmoney.com/api/qt/ulist.np/get",
        headers=EM_HEADERS,
        params={"fields": EM_FIELDS_STR, "fltt": "2", "secids": ",".join(secids)},
        timeout=10,
    )
    resp.raise_for_status()
    rows = (resp.json().get("data") or {}).get("diff") or []
    return _parse_em_rows(rows)


# ========== 统一 fetch：三级降级 ==========

_SOURCES = (
    ("tencent", _fetch_quotes_tencent),
    ("sina", _fetch_quotes_sina),
    ("eastmoney", _fetch_quotes_eastmoney),
)


def fetch_quotes_by_codes(codes: list[str]) -> dict[str, QuoteDTO]:
    """批量查询行情。降级链：腾讯 → 新浪 → 东方财富。"""
    if not codes:
        return {}
    for name, fn in _SOURCES:
        try:
            result = fn(codes)
            if result:
                logger.debug("[quote] 数据源 {} 返回 {} 只", name, len(result))
                return result
            logger.debug("[quote] {} 返回空，尝试下一源", name)
        except Exception as e:
            logger.warning("[quote] {} 失败: {}", name, e)
    logger.warning("[quote] 所有数据源均失败")
    return {}


# ========== 热缓存：高频刷新 ==========

def get_hot_codes() -> list[str]:
    """从 DB 收集当前需要监控的代码（自选+持仓+规则）。"""
    from db.database import SessionLocal
    from db.models import Position, Rule, Watchlist
    from sqlalchemy import select

    codes: set[str] = set()
    try:
        with SessionLocal() as db:
            for p in db.scalars(select(Position)):
                codes.add(p.code)
            for w in db.scalars(select(Watchlist)):
                codes.add(w.code)
            for r in db.scalars(select(Rule).where(Rule.enabled == 1)):
                codes.add(r.code)
    except Exception as e:
        logger.warning("[quote] 获取热代码列表失败: {}", e)
    return list(codes)


def refresh_hot_cache() -> dict[str, QuoteDTO]:
    """刷新热缓存。"""
    global _HOT_CACHE, _HOT_CACHE_TS

    codes = get_hot_codes()
    if not codes:
        return _HOT_CACHE

    result = fetch_quotes_by_codes(codes)
    if result:
        _HOT_CACHE = result
        _HOT_CACHE_TS = time.time()
        logger.info("[quote] 热缓存已刷新，{} 只", len(result))
    else:
        logger.warning("[quote] 热缓存刷新失败，保留旧缓存")
    return _HOT_CACHE


async def refresh_quote_cache() -> None:
    """后台定时任务：刷新热缓存。"""
    from core.market_clock import is_trading_now

    if _HOT_CACHE and not is_trading_now():
        return
    import asyncio
    await asyncio.to_thread(refresh_hot_cache)


# ========== 全量缓存：按需低频 ==========

def _fetch_all_a_codes() -> list[str]:
    """从 baostock 拉全 A 股代码列表（带 TTL）。"""
    global _ALL_CODES_CACHE, _ALL_CODES_CACHE_TS

    if _ALL_CODES_CACHE and time.time() - _ALL_CODES_CACHE_TS < _ALL_CODES_TTL:
        return _ALL_CODES_CACHE

    try:
        import baostock as bs
        bs.login()
        rs = bs.query_all_stock()
        codes: list[str] = []
        while rs.next():
            row = rs.get_row_data()  # ['sh.600000', '1', '名称']
            bs_code = row[0] if row else ""
            if not bs_code or "." not in bs_code:
                continue
            num = bs_code.split(".")[1]
            if len(num) != 6 or not num.isdigit():
                continue
            # 仅保留 A 股：沪 60/68，深 00/30
            if num[:2] in ("60", "68", "00", "30"):
                codes.append(num)
        bs.logout()
        if codes:
            _ALL_CODES_CACHE = codes
            _ALL_CODES_CACHE_TS = time.time()
            logger.info("[quote] 全 A 股代码列表已刷新，{} 只", len(codes))
        return _ALL_CODES_CACHE
    except Exception as e:
        logger.warning("[quote] 拉取全 A 股代码列表失败: {}", e)
        return _ALL_CODES_CACHE


def _fetch_full_eastmoney() -> dict[str, QuoteDTO]:
    """东财全量（一次请求拉全部）。"""
    url = "http://push2.eastmoney.com/api/qt/clist/get"
    base_params = {
        "pn": "1", "pz": "500", "po": "1", "np": "1",
        "fltt": "2", "invt": "2", "fid": "f12",
        "fs": EM_FS_FULL, "fields": EM_FIELDS_STR,
    }
    resp = requests.get(url, headers=EM_HEADERS, params=base_params, timeout=15)
    resp.raise_for_status()
    data = resp.json().get("data") or {}
    total = data.get("total", 0)
    rows = data.get("diff") or []
    result = _parse_em_rows(rows)
    pages = (total + 499) // 500
    for pn in range(2, pages + 1):
        params = {**base_params, "pn": str(pn)}
        r = requests.get(url, headers=EM_HEADERS, params=params, timeout=15)
        r.raise_for_status()
        page_rows = (r.json().get("data") or {}).get("diff") or []
        result.update(_parse_em_rows(page_rows))
    return result


def fetch_full_market() -> dict[str, QuoteDTO]:
    """全量 A 股行情。主源东财（一次拉全），失败用 baostock 代码表 + 腾讯分批。"""
    global _FULL_CACHE, _FULL_CACHE_TS

    # 主源：东方财富
    try:
        result = _fetch_full_eastmoney()
        if result:
            _FULL_CACHE = result
            _FULL_CACHE_TS = time.time()
            logger.info("[quote] 全量缓存已刷新 (eastmoney)，{} 只", len(result))
            return result
    except Exception as e:
        logger.warning("[quote] 全量东财失败，降级腾讯: {}", e)

    # 降级：baostock 代码表 + 腾讯分批
    codes = _fetch_all_a_codes()
    if not codes:
        return _FULL_CACHE
    try:
        result = _fetch_quotes_tencent(codes)
        if result:
            _FULL_CACHE = result
            _FULL_CACHE_TS = time.time()
            logger.info("[quote] 全量缓存已刷新 (tencent)，{} 只", len(result))
            return result
    except Exception as e:
        logger.warning("[quote] 全量腾讯失败: {}", e)
    return _FULL_CACHE


# ========== 统一读接口 ==========

def get_cached_quotes() -> tuple[dict[str, QuoteDTO], float]:
    """返回热缓存 + 全量缓存合并，热数据覆盖全量。"""
    merged = {**_FULL_CACHE, **_HOT_CACHE}
    ts = max(_HOT_CACHE_TS, _FULL_CACHE_TS)
    return merged, ts


def fetch_spot(code: str) -> QuoteDTO | None:
    """单只行情：热缓存 → 全量缓存 → 实时查询。"""
    q = _HOT_CACHE.get(code) or _FULL_CACHE.get(code)
    if q:
        return q
    result = fetch_quotes_by_codes([code])
    return result.get(code)


def fetch_spot_all(use_cache: bool = True) -> dict[str, QuoteDTO]:
    """全量行情（兼容旧接口，按需调用）。"""
    if use_cache and _FULL_CACHE:
        return _FULL_CACHE
    return fetch_full_market()
