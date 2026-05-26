"""规则 API（DEV §5.4）。"""
from __future__ import annotations

import json

from fastapi import APIRouter, Depends, Query
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from api._response import fail, success
from db.database import get_db
from db.models import Rule
from schemas.rule import RuleCreate, RuleOut, RuleUpdate, _validate_params

router = APIRouter(prefix="/rules", tags=["rules"])


def _to_out(r: Rule) -> RuleOut:
    return RuleOut(
        id=r.id,
        code=r.code,
        name=r.name,
        rule_type=r.rule_type,
        params=json.loads(r.params) if r.params else {},
        enabled=bool(r.enabled),
        remark=r.remark,
        created_at=r.created_at,
        updated_at=r.updated_at,
    )


@router.get("")
def list_rules(
    code: str | None = Query(default=None),
    enabled: bool | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = select(Rule).order_by(Rule.created_at.desc())
    if code:
        stmt = stmt.where(Rule.code == code)
    if enabled is not None:
        stmt = stmt.where(Rule.enabled == (1 if enabled else 0))
    rules = list(db.scalars(stmt))
    return success([_to_out(r).model_dump(mode="json") for r in rules])


@router.post("")
def add_rule(payload: RuleCreate, db: Session = Depends(get_db)):
    r = Rule(
        code=payload.code.strip(),
        name=payload.name,
        rule_type=payload.rule_type,
        params=json.dumps(payload.params, ensure_ascii=False),
        enabled=1 if payload.enabled else 0,
        remark=payload.remark,
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return success(_to_out(r).model_dump(mode="json"))


@router.put("/{rid}")
def update_rule(rid: int, payload: RuleUpdate, db: Session = Depends(get_db)):
    r = db.get(Rule, rid)
    if not r:
        return fail(4004, "规则不存在")
    data = payload.model_dump(exclude_unset=True)

    # 若只改 params 未改 rule_type，结合 DB 中的 rule_type 二次校验
    if "params" in data and "rule_type" not in data:
        try:
            _validate_params(r.rule_type, data["params"])
        except ValidationError as e:
            return fail(4002, f"params 校验失败：{e.errors()[0]['msg']}")

    if "name" in data:
        r.name = data["name"]
    if "rule_type" in data:
        r.rule_type = data["rule_type"]
    if "params" in data:
        r.params = json.dumps(data["params"], ensure_ascii=False)
    if "enabled" in data:
        r.enabled = 1 if data["enabled"] else 0
    if "remark" in data:
        r.remark = data["remark"]

    db.commit()
    db.refresh(r)
    return success(_to_out(r).model_dump(mode="json"))


@router.patch("/{rid}/toggle")
def toggle_rule(rid: int, db: Session = Depends(get_db)):
    r = db.get(Rule, rid)
    if not r:
        return fail(4004, "规则不存在")
    r.enabled = 0 if r.enabled else 1
    db.commit()
    db.refresh(r)
    return success(_to_out(r).model_dump(mode="json"))


@router.delete("/{rid}")
def delete_rule(rid: int, db: Session = Depends(get_db)):
    r = db.get(Rule, rid)
    if not r:
        return fail(4004, "规则不存在")
    db.delete(r)
    db.commit()
    return success({"id": rid})
