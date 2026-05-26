"""统一响应封装。

业务错误一律 HTTP 200 + envelope，前端拦截器看 code != 0 判断失败。
仅在框架级错误（认证/系统）时才用非 200 HTTP 状态码。
"""
from __future__ import annotations

from typing import Any


def success(data: Any = None, msg: str = "ok") -> dict:
    return {"code": 0, "msg": msg, "data": data}


def fail(code: int, msg: str) -> dict:
    return {"code": code, "msg": msg, "data": None}
