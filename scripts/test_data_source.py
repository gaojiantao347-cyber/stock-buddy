"""数据源联调脚本。

运行：python scripts/test_data_source.py
"""
from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT / "backend"))

from data_source.fundamental import fetch_individual_info  # noqa: E402
from data_source.kline import fetch_daily_kline, fetch_minute_kline  # noqa: E402
from data_source.quote import fetch_spot, fetch_spot_all  # noqa: E402


def main() -> int:
    print("→ 全量实时行情...")
    quotes = fetch_spot_all()
    print(f"  共 {len(quotes)} 只，前 5：")
    for code, q in list(quotes.items())[:5]:
        print(f"    {code} {q.name:<8} 价={q.price}  涨跌={q.change_pct}%  量={q.volume}")

    print("→ 茅台单只：")
    mt = fetch_spot("600519")
    if mt:
        print(f"    600519 {mt.name}  价={mt.price}  PE={mt.pe}  市值={mt.market_cap}")
    else:
        print("    未找到")

    print("→ 茅台日K (最近 5 根)：")
    kl = fetch_daily_kline("600519", days=5)
    for k in kl[-5:]:
        print(f"    {k.date}  O={k.open} H={k.high} L={k.low} C={k.close}  涨跌={k.change_pct}%")

    print("→ 茅台 1 分钟K (最近 3 根)：")
    mkl = fetch_minute_kline("600519", period="1")
    for k in mkl[-3:]:
        print(f"    {k.date}  O={k.open} C={k.close}")

    print("→ 茅台基本面：")
    info = fetch_individual_info("600519")
    if info:
        for key, val in list(info.items())[:10]:
            print(f"    {key}: {val}")
    else:
        print("    空")
    return 0


if __name__ == "__main__":
    sys.exit(main())
