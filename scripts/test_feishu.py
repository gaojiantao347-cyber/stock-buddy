"""飞书 Webhook 联调脚本。

运行：在项目根  python scripts/test_feishu.py
依赖 backend/.env 中已配置 FEISHU_WEBHOOK。
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT / "backend"))

from notifier.feishu import send_card, send_text  # noqa: E402


_DEMO_CARD = {
    "config": {"wide_screen_mode": True},
    "header": {
        "title": {"tag": "plain_text", "content": "Stock Buddy · 联调测试"},
        "template": "blue",
    },
    "elements": [
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": "**这是一张极简测试卡片**\n用于验证 Webhook 连通。",
            },
        }
    ],
}


async def main() -> int:
    print("→ 发送文本消息...")
    ok_text = await send_text("Stock Buddy 飞书联调测试")
    print(f"  {'OK' if ok_text else 'FAIL'}")

    print("→ 发送卡片消息...")
    ok_card = await send_card(_DEMO_CARD)
    print(f"  {'OK' if ok_card else 'FAIL'}")

    return 0 if (ok_text and ok_card) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
