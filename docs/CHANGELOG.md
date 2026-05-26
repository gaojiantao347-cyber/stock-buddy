# CHANGELOG

## 2026-05-25 P0 联调与验收

### 已完成验证

- 后端 Checker 单测通过：`backend/tests/test_checkers.py` 共 15 个用例全部通过。
- 数据库初始化通过：`python scripts/init_db.py` 成功创建 `positions`、`watchlist`、`rules`、`alerts`、`quote_cache` 5 张表。
- FastAPI P0 路由已注册：持仓、自选、规则、行情、提醒相关接口均存在于 `/api/v1` 下。
- 前端生产构建通过：`pnpm --dir frontend build` 成功，仅有 Vite chunk size 警告。
- 4 种 P0 Checker 已覆盖单测：止盈、止损、价格、均线。

### 本次修复

- `backend/data_source/quote.py` 增加实时行情 fallback：优先调用 `ak.stock_zh_a_spot_em()`，失败后尝试 `ak.stock_zh_a_spot()`。

### Known Issues

- 当前网络环境下 `ak.stock_zh_a_spot_em()` 多次返回 `RemoteDisconnected`，fallback `ak.stock_zh_a_spot()` 多次返回 HTML 导致 `JSONDecodeError`，因此“盘中 10 秒内更新实时行情”未通过自动验收。
- 日 K 接口 `ak.stock_zh_a_hist()` 在本次复测中也出现 `RemoteDisconnected`，分钟 K 与基本面接口曾返回有效数据。
- 飞书真实推送未执行：该操作会向外部群聊发送消息，需要人工确认后单独运行 `python scripts/test_feishu.py`。
- 卡片按钮跳转、30 分钟去重、Web 页面真实浏览器操作、连续 1 个交易日运行未在本次会话中完成，需要人工联调验收。

### PRD §9.1 当前状态

- 已勾选：至少 4 种规则可触发。
- 未勾选：其余项目仍需真实接口/浏览器/飞书/交易日运行验证。
