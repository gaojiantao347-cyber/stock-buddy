"""初始化 SQLite，创建第一阶段全部表。

运行：在项目根执行  python scripts/init_db.py
（脚本会把 backend 加入 sys.path）
"""
from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROJECT_ROOT / "backend"))

from db.database import Base, engine  # noqa: E402
import db.models  # noqa: E402, F401  触发模型注册


def main() -> None:
    Base.metadata.create_all(engine)
    tables = sorted(Base.metadata.tables.keys())
    print(f"Created {len(tables)} tables in {engine.url.database}:")
    for t in tables:
        print(f"  - {t}")


if __name__ == "__main__":
    main()
