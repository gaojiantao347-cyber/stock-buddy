"""checkers 包。

末尾显式 import 4 种 P0 Checker，触发 @register 把它们注入 CHECKERS。
新增 Checker 时记得在这里加一行 import。
"""
from core.checkers.base import CHECKERS, BaseChecker, register  # noqa: F401
from core.checkers.context import CheckContext  # noqa: F401

# 注册 P0 Checker（导入即注册）
from core.checkers import stop_loss, stop_profit, price, ma  # noqa: E402, F401
