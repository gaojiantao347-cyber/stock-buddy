"""基本面封装。"""
from __future__ import annotations

import time

import akshare as ak
import pandas as pd

from utils.helpers import retry
from utils.logger import logger

# TTL 缓存：key = code，value = (data_dict, timestamp)
_FUND_CACHE: dict[str, tuple[dict, float]] = {}
_FUND_TTL = 3600  # 基本面数据 1 小时不变


@retry()
def _fetch_info_df(code: str) -> pd.DataFrame:
    return ak.stock_individual_info_em(symbol=code)


def _fetch_roe(code: str) -> str | None:
    """同花顺财务摘要的最新 ROE。失败返回 None。"""
    try:
        df = ak.stock_financial_abstract_ths(symbol=code, indicator="按报告期")
        if df is None or df.empty or "净资产收益率" not in df.columns:
            return None
        val = df.iloc[-1].get("净资产收益率")
        if val is None or val == "" or val is False:
            return None
        return str(val)
    except Exception as e:
        logger.warning("[fundamental] {} ROE 拉取失败: {}", code, e)
        return None


def fetch_individual_info(code: str) -> dict:
    """个股基本信息。返回 {item: value} 字典；失败返回仅含 ROE 的 dict 或空 dict。带 TTL 缓存。"""
    if code in _FUND_CACHE:
        cached, ts = _FUND_CACHE[code]
        if time.time() - ts < _FUND_TTL:
            return cached
    result: dict = {}
    try:
        df = _fetch_info_df(code)
        if df is not None and not df.empty:
            for row in df.to_dict("records"):
                item = row.get("item")
                if item is not None:
                    result[str(item)] = row.get("value")
        else:
            logger.warning("[fundamental] {} 基本信息为空", code)
    except Exception as e:
        logger.warning("[fundamental] {} 基本信息接口失败: {}", code, e)
    roe = _fetch_roe(code)
    if roe is not None:
        result["净资产收益率"] = roe
    if result:
        _FUND_CACHE[code] = (result, time.time())
    return result
