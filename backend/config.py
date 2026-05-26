"""配置加载：读取 backend/.env，pydantic 做类型校验。"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

_BACKEND_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _BACKEND_DIR.parent
_ENV_PATH = _BACKEND_DIR / ".env"

if _ENV_PATH.exists():
    load_dotenv(_ENV_PATH)

class Settings(BaseModel):
    db_path: str = Field(default="./data/stock.db")
    feishu_webhook: str = Field(default="")
    anthropic_api_key: str = Field(default="")
    claude_model: str = Field(default="claude-sonnet-4-6")
    web_base_url: str = Field(default="http://localhost:5173")
    quote_interval: int = Field(default=10)
    alert_dedup_minutes: int = Field(default=30)
    log_level: str = Field(default="INFO")

    @property
    def project_root(self) -> Path:
        return _PROJECT_ROOT

    @property
    def db_abspath(self) -> Path:
        p = Path(self.db_path)
        return p if p.is_absolute() else (_PROJECT_ROOT / p).resolve()

    @property
    def log_dir(self) -> Path:
        return (_PROJECT_ROOT / "data" / "logs").resolve()


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        db_path=os.getenv("DB_PATH", "./data/stock.db"),
        feishu_webhook=os.getenv("FEISHU_WEBHOOK", ""),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", ""),
        claude_model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-6"),
        web_base_url=os.getenv("WEB_BASE_URL", "http://localhost:5173"),
        quote_interval=int(os.getenv("QUOTE_INTERVAL", "10")),
        alert_dedup_minutes=int(os.getenv("ALERT_DEDUP_MINUTES", "30")),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )


settings = get_settings()
