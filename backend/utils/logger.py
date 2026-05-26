"""loguru 日志：控制台 + 按天滚动文件 data/logs/app_YYYY-MM-DD.log。"""
from __future__ import annotations

import sys

from loguru import logger

from config import settings

if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

settings.log_dir.mkdir(parents=True, exist_ok=True)

logger.remove()
logger.add(sys.stderr, level=settings.log_level)
logger.add(
    settings.log_dir / "app_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    encoding="utf-8",
    level=settings.log_level,
)

__all__ = ["logger"]
