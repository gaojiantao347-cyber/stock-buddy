"""通用工具：@retry 装饰器。"""
from __future__ import annotations

import time
from functools import wraps
from typing import Callable, TypeVar

from utils.logger import logger

T = TypeVar("T")


def retry(max_attempts: int = 3, backoff: float = 2.0):
    """同步函数指数退避重试。最终失败打日志并返回 None，不抛异常。"""

    def deco(fn: Callable[..., T]) -> Callable[..., T | None]:
        @wraps(fn)
        def wrapper(*args, **kwargs):
            delay = 1.0
            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except Exception as e:
                    if attempt == max_attempts:
                        logger.error(
                            "[retry] {} 最终失败 ({}/{}): {}",
                            fn.__name__, attempt, max_attempts, e,
                        )
                        return None
                    logger.warning(
                        "[retry] {} 第 {} 次失败，{}s 后重试: {}",
                        fn.__name__, attempt, delay, e,
                    )
                    time.sleep(delay)
                    delay *= backoff
            return None

        return wrapper

    return deco
