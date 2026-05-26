"""规则引擎主循环（DEV §6.1）。

每个 tick 执行：盘中检查 → 收集 code → 拉行情 → 写 quote_cache →
加载规则 → 预热 K 线 → dispatch checker → 防重 → 触发(Alert)。

飞书推送由 T1.9 接管，本任务仅在触发时写 Alert + 日志。
"""
from __future__ import annotations

import asyncio
import json

from sqlalchemy import select

from core.checkers import CHECKERS, CheckContext
from core.deduper import is_recently_alerted
from core.market_clock import is_trading_now
from config import settings
from data_source.kline import fetch_daily_kline
from data_source.quote import get_cached_quotes
from db.database import SessionLocal
from db.models import Alert, Position, QuoteCache, Rule, Watchlist
from notifier.feishu import build_alert_card, send_card
from schemas.kline import KlineDTO
from schemas.quote import QuoteDTO
from utils.logger import logger


def _persist_quotes(codes: list[str], quotes: dict[str, QuoteDTO]) -> None:
    """把当前轮行情写入 quote_cache 表（UPSERT 风格）。"""
    with SessionLocal() as db:
        for code in codes:
            q = quotes.get(code)
            if not q:
                continue
            row = db.get(QuoteCache, code)
            payload = json.dumps(q.model_dump(), ensure_ascii=False)
            if row:
                row.name = q.name
                row.price = q.price
                row.change_pct = q.change_pct
                row.volume = q.volume
                row.turnover = q.turnover
                row.data = payload
            else:
                db.add(QuoteCache(
                    code=code, name=q.name, price=q.price,
                    change_pct=q.change_pct, volume=q.volume,
                    turnover=q.turnover, data=payload,
                ))
        db.commit()


def _load_klines(codes: set[str], days: int) -> dict[str, list[KlineDTO]]:
    cache: dict[str, list[KlineDTO]] = {}
    for code in codes:
        kl = fetch_daily_kline(code, days=days)
        if kl:
            cache[code] = kl
    return cache


async def _trigger_alert(rule: Rule, quote: QuoteDTO, message: str | None, change_pct: float | None = None) -> None:
    """构造卡片 → 推飞书 → 写 Alert（记录推送结果）。"""
    name = quote.name or rule.code
    card = build_alert_card(
        stock_name=name,
        code=rule.code,
        message=message or "(无说明)",
        price=quote.price,
        change_pct=quote.change_pct,
        web_base_url=settings.web_base_url,
    )
    ok = await send_card(card)
    with SessionLocal() as db:
        db.add(Alert(
            rule_id=rule.id,
            code=rule.code,
            trigger_price=quote.price,
            trigger_change_pct=change_pct,
            message=message,
            sent_success=1 if ok else 0,
        ))
        db.commit()
    logger.info(
        "[rule_engine] triggered rule_id={} code={} sent={} msg={}",
        rule.id, rule.code, ok, message,
    )


async def run() -> None:
    if not is_trading_now():
        logger.debug("[rule_engine] skip: not in trading hours")
        return

    # 1. 收集监控目标
    with SessionLocal() as db:
        positions = list(db.scalars(select(Position)))
        watchlist = list(db.scalars(select(Watchlist)))
        rules = list(db.scalars(select(Rule).where(Rule.enabled == 1)))

    codes: set[str] = set()
    for p in positions:
        codes.add(p.code)
    for w in watchlist:
        codes.add(w.code)
    for r in rules:
        codes.add(r.code)

    if not codes:
        logger.debug("[rule_engine] tick: 无监控目标")
        return

    # 2. 从缓存读行情
    quotes, _ts = get_cached_quotes()
    if not quotes:
        logger.warning("[rule_engine] 行情为空，跳过本轮")
        return

    # 3. 持久化 quote_cache
    await asyncio.to_thread(_persist_quotes, list(codes), quotes)

    # 4. 预热 K 线（仅 ma 规则需要）
    ma_codes: set[str] = set()
    max_period = 0
    for r in rules:
        if r.rule_type == "ma":
            ma_codes.add(r.code)
            try:
                p = int(json.loads(r.params).get("period", 0))
                if p > max_period:
                    max_period = p
            except Exception:
                pass
    kline_cache: dict[str, list[KlineDTO]] = {}
    if ma_codes and max_period > 0:
        kline_cache = await asyncio.to_thread(_load_klines, ma_codes, max_period + 5)

    # 5. 上下文
    ctx = CheckContext(positions=positions, kline_cache=kline_cache)

    # 6. 分发 Checker
    triggered = 0
    for rule in rules:
        q = quotes.get(rule.code)
        if not q:
            continue
        checker = CHECKERS.get(rule.rule_type)
        if checker is None:
            continue
        try:
            ok, msg, pct = checker.check(rule, q, ctx)
        except Exception as e:
            logger.error("[rule_engine] checker {} 异常: {}", rule.id, e)
            continue
        if not ok:
            continue
        retrigger_pct = None
        try:
            pct = json.loads(rule.params).get("retrigger_pct")
            retrigger_pct = float(pct) if pct is not None else None
        except Exception:
            pass
        # 每次检查独立 session，避免事务隔离导致读不到刚写入的 Alert
        with SessionLocal() as db:
            if is_recently_alerted(db, rule.id, current_change_pct=pct, retrigger_pct=retrigger_pct):
                continue
        await _trigger_alert(rule, q, msg, change_pct=pct)
        triggered += 1

    logger.info(
        "[rule_engine] tick: codes={} rules={} triggered={}",
        len(codes), len(rules), triggered,
    )
