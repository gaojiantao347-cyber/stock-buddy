"""Checker 抽象与注册表。

每种规则类型一个 Checker，子类继承 BaseChecker，文件末尾用 @register 注册。
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.checkers.context import CheckContext
    from db.models import Rule
    from schemas.quote import QuoteDTO


class BaseChecker(ABC):
    rule_type: str = ""

    @abstractmethod
    def check(
        self,
        rule: "Rule",
        quote: "QuoteDTO",
        context: "CheckContext",
    ) -> tuple[bool, str | None, float | None]:
        """返回 (是否触发, 触发说明, 当前触发百分比)。"""
        raise NotImplementedError


CHECKERS: dict[str, BaseChecker] = {}


def register(cls: type[BaseChecker]) -> type[BaseChecker]:
    if not cls.rule_type:
        raise ValueError(f"{cls.__name__} 缺少 rule_type 字段")
    CHECKERS[cls.rule_type] = cls()
    return cls
