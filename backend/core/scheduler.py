"""APScheduler 调度入口。"""
from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import settings
from core import rule_engine
from data_source.quote import refresh_quote_cache
from utils.logger import logger

scheduler = AsyncIOScheduler(timezone="Asia/Shanghai")


def start() -> None:
    if scheduler.running:
        return
    scheduler.add_job(
        rule_engine.run,
        trigger="interval",
        seconds=settings.quote_interval,
        id="rule_engine_tick",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    scheduler.add_job(
        refresh_quote_cache,
        trigger="interval",
        seconds=settings.quote_interval,
        id="quote_cache_refresh",
        max_instances=1,
        coalesce=True,
        replace_existing=True,
    )
    scheduler.start()
    logger.info("[scheduler] 启动，tick = {}s", settings.quote_interval)


def shutdown() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("[scheduler] 已停止")
