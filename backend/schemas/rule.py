"""规则 API 数据契约。

params 按 rule_type 分派校验：P0 四种强校验，P3 类型先留空（注册后再校验）。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator

RuleType = Literal[
    "stop_loss",
    "stop_profit",
    "price",
    "ma",
    "volume_break",
    "volume_shrink",
    "intraday_surge",
    "intraday_drop",
    "money_inflow",
    "money_outflow",
]


# ---------- P0 params 校验类 ----------


class StopLossParams(BaseModel):
    pct: float = Field(..., lt=0, description="止损百分比（负数），如 -5 表示 -5%")
    retrigger_pct: float | None = Field(default=None, gt=0, description="二次触发阈值，波动超过此值才再次推送，如 1 表示 1%")


class StopProfitParams(BaseModel):
    pct: float = Field(..., gt=0)
    retrigger_pct: float | None = Field(default=None, gt=0)


class PriceParams(BaseModel):
    op: Literal["<", ">", "<=", ">="]
    price: float = Field(..., gt=0)


class MaParams(BaseModel):
    period: int = Field(..., gt=0, description="均线周期，如 5/10/20")
    direction: Literal["break_up", "break_down"]


# rule_type → params 校验类映射；未列出的类型不强校验
PARAMS_VALIDATORS: dict[str, type[BaseModel]] = {
    "stop_loss": StopLossParams,
    "stop_profit": StopProfitParams,
    "price": PriceParams,
    "ma": MaParams,
}


def _validate_params(rule_type: str, params: dict) -> None:
    """按 rule_type 校验 params；不匹配的类型放行（P3 预留）。"""
    cls = PARAMS_VALIDATORS.get(rule_type)
    if cls is not None:
        cls.model_validate(params)


class RuleCreate(BaseModel):
    code: str = Field(..., min_length=1, max_length=16)
    name: str | None = None
    rule_type: RuleType
    params: dict[str, Any]
    enabled: bool = True
    remark: str | None = None

    @model_validator(mode="after")
    def _check(self):
        _validate_params(self.rule_type, self.params)
        return self


class RuleUpdate(BaseModel):
    name: str | None = None
    rule_type: RuleType | None = None
    params: dict[str, Any] | None = None
    enabled: bool | None = None
    remark: str | None = None

    @model_validator(mode="after")
    def _check(self):
        # 仅当同时给出 rule_type + params 时整体校验；
        # 只改 params 不改 rule_type 时由 API 层结合数据库现有 rule_type 校验
        if self.rule_type and self.params is not None:
            _validate_params(self.rule_type, self.params)
        return self


class RuleOut(BaseModel):
    id: int
    code: str
    name: str | None = None
    rule_type: str
    params: dict[str, Any]
    enabled: bool
    remark: str | None = None
    created_at: datetime
    updated_at: datetime
