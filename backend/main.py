"""FastAPI 应用入口。运行：cd backend && python main.py"""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.alerts import router as alerts_router
from api.positions import router as positions_router
from api.quote import router as quote_router
from api.rules import router as rules_router
from api.watchlist import router as watchlist_router
from config import settings
from core import scheduler as sched
from data_source.quote import refresh_quote_cache
from utils.logger import logger


def ok(data=None) -> dict:
    return {"code": 0, "msg": "ok", "data": data}


@asynccontextmanager
async def lifespan(app: FastAPI):
    sched.start()
    await refresh_quote_cache()
    logger.info("Stock Buddy backend started (model={}, db={})", settings.claude_model, settings.db_abspath)
    yield
    sched.shutdown()
    logger.info("Stock Buddy backend stopped")


app = FastAPI(title="Stock Buddy", version="0.1.0", lifespan=lifespan)


@app.get("/health")
async def health() -> dict:
    return ok({"status": "up"})


app.include_router(positions_router, prefix="/api/v1")
app.include_router(watchlist_router, prefix="/api/v1")
app.include_router(rules_router, prefix="/api/v1")
app.include_router(quote_router, prefix="/api/v1")
app.include_router(alerts_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
