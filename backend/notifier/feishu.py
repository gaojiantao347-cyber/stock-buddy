"""飞书自定义机器人 Webhook 推送。

仅做最小连通能力：
- send_text(text): 纯文本消息
- send_card(card): 交互卡片（card 为飞书卡片 schema 的 dict）

错误（webhook 未配置、网络异常、返回 code != 0）打日志返回 False，不抛。
"""
from __future__ import annotations

import httpx

from config import settings
from utils.logger import logger

_TIMEOUT = 5.0


async def _post(payload: dict) -> bool:
    webhook = settings.feishu_webhook
    if not webhook or "xxxxx" in webhook:
        logger.warning("[feishu] FEISHU_WEBHOOK 未配置，跳过推送")
        return False
    try:
        async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
            resp = await client.post(webhook, json=payload)
            resp.raise_for_status()
            body = resp.json()
    except Exception as e:
        logger.error("[feishu] 推送异常：{}", e)
        return False

    code = body.get("code", body.get("StatusCode"))
    if code not in (0, None):
        logger.error("[feishu] 推送失败 code={} body={}", code, body)
        return False
    return True


async def send_text(text: str) -> bool:
    return await _post({"msg_type": "text", "content": {"text": text}})


async def send_card(card: dict) -> bool:
    return await _post({"msg_type": "interactive", "card": card})


def build_alert_card(
    *,
    stock_name: str,
    code: str,
    message: str,
    price: float | None,
    change_pct: float | None,
    web_base_url: str,
) -> dict:
    """构造规则触发卡片（仅 card 部分，send_card 会自动包外壳）。"""
    pct = change_pct if change_pct is not None else 0.0
    price_text = f"¥{price:g}" if price is not None else "—"
    color = "red" if pct >= 0 else "green"
    return {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": f"Stock 提醒 · {stock_name} ({code})"},
            "template": color,
        },
        "elements": [
            {
                "tag": "div",
                "fields": [
                    {
                        "is_short": True,
                        "text": {"tag": "lark_md", "content": f"**当前价**\n{price_text}"},
                    },
                    {
                        "is_short": True,
                        "text": {"tag": "lark_md", "content": f"**涨跌幅**\n{pct:+.2f}%"},
                    },
                ],
            },
            {"tag": "div", "text": {"tag": "lark_md", "content": f"**触发**：{message}"}},
            {
                "tag": "action",
                "actions": [
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": "查看详情"},
                        "url": f"{web_base_url}/stock/{code}",
                        "type": "primary",
                    }
                ],
            },
            {
                "tag": "note",
                "elements": [
                    {"tag": "plain_text", "content": "— Stock Buddy · 自动提醒"}
                ],
            },
        ],
    }
