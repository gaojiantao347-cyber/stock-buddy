# Stock Buddy - 开发执行计划（PLAN）

> 版本：v1.0
> 创建日期：2026-05-21
> 负责人：gaojiantao
> 文档定位：面向 Claude Code 的**任务级执行计划**，把 [PRD.md](./PRD.md) 的需求和 [DEV.md](./DEV.md) 的技术方案拆成可逐个领取、独立验收的原子任务。
> 阅读顺序：先 PRD → 再 DEV → 最后本文件。

---

## 0. 使用说明

### 0.1 文档定位

- PRD 回答 **做什么**，DEV 回答 **怎么做**，本文档回答 **下一步具体做哪件事、做完怎么验**。
- 每个任务粒度控制在 **1-4 小时**，单次 Claude Code 会话能完成、能验收。
- 任务有编号（`T<阶段>.<序号>`），跨文档/Issue/对话中引用统一用编号。

### 0.2 任务模板

每个任务遵循以下结构：

```
### T<阶段>.<序号> 任务名
- 目标：一句话说清楚做完后世界会有什么不同
- 前置依赖：T1.1, T1.2（无依赖写"无"）
- 变更文件：列出新增/修改的文件路径
- 产出物：API / 表 / 页面 / 脚本 / 单测
- 验证方式：可执行的验证命令或人工操作步骤
- 预计工时：1-4h
- 执行提示：可直接粘贴给 Claude Code 的提示词草稿
```

### 0.3 推进规则

1. **串行优先**：编号小的任务先做完再做大的。同阶段内可并行的任务在「前置依赖」列体现。
2. **不跳验证**：每个任务完成后必须执行「验证方式」中的步骤通过，再进入下一个任务。
3. **不改超出范围**：每个任务只动自己列出的文件，发现脏代码记到 [§8 常见陷阱](#8-常见陷阱与规避) 或新建任务，不顺手改。
4. **可中断**：每个任务都是一个独立单元，做完即可提交一次 commit。

### 0.4 工时合计预估

| 阶段 | 任务数 | 预计工时 |
|---|---:|---:|
| 阶段 0：初始化 | 5 | 6-10h |
| 阶段 1：P0 MVP | 15 | 35-50h |
| 阶段 2：P1 资讯 | 8 | 18-26h |
| 阶段 3：P2 热门榜 | 5 | 10-15h |
| 阶段 4：P3 高级规则 + AI | 7 | 15-22h |
| **合计** | **40** | **84-123h** |

按每周 10-15h 投入估算约 **6-12 周** 可完成 P0~P3 全功能。

---

## 1. 阶段 0：项目初始化

> 目标：把空仓库变成一个能跑起来的最小骨架（前后端都能起，但还没有业务功能）。

### T0.1 创建项目目录结构

- 目标：按 [DEV §3](./DEV.md#3-项目目录结构) 创建空目录与占位文件，让后续任务可以直接往里填代码。
- 前置依赖：无
- 变更文件：
  - 新增：`backend/`、`frontend/`、`data/`、`scripts/` 全套子目录
  - 新增：`.gitignore`（覆盖 `data/`、`venv/`、`node_modules/`、`.env`、`__pycache__/`、`*.pyc`、`dist/`）
  - 新增：`README.md`（链接 PRD/DEV/PLAN）
- 产出物：完整的目录骨架，根目录 `tree` 输出与 DEV §3 一致
- 验证方式：
  - 执行 `tree /F /A backend frontend` (Windows PowerShell) 输出与 DEV §3 一致
  - `git status` 看不到 `data/`、`venv/`、`.env` 这些被忽略的路径
- 预计工时：1h
- 执行提示：
  > 按 docs/DEV.md §3 创建完整目录骨架，所有 Python 包补 `__init__.py` 空文件，所有空目录补 `.gitkeep`。配置 .gitignore 屏蔽 data/、venv/、node_modules/、.env、__pycache__/。

### T0.2 后端基础骨架与配置加载

- 目标：FastAPI 能起，能加载 `.env`，能打印 hello。
- 前置依赖：T0.1
- 变更文件：
  - 新增：`backend/main.py`、`backend/config.py`、`backend/utils/logger.py`、`backend/.env.example`、`backend/requirements.txt`
- 产出物：
  - `requirements.txt` 包含 DEV §2.1 的所有后端依赖（暂可不写版本，安装后用 `pip freeze` 锁定）
  - `python main.py` 启动后访问 `http://localhost:8000/health` 返回 `{"code":0,"msg":"ok","data":{"status":"up"}}`
  - `config.py` 通过 `pydantic-settings` 或 `python-dotenv` 加载 `.env`
  - `logger.py` 用 loguru，按天分文件落到 `data/logs/`
- 验证方式：
  - `cd backend && python -m venv venv && .\venv\Scripts\activate && pip install -r requirements.txt`
  - `python main.py` 启动
  - 浏览器或 `curl http://localhost:8000/health` 返回成功
  - `data/logs/app_YYYY-MM-DD.log` 文件被创建
- 预计工时：2h
- 执行提示：
  > 创建 backend/main.py（FastAPI app，挂一个 /health 路由）、config.py（用 pydantic-settings 加载 .env，字段见 DEV §11.1）、utils/logger.py（loguru，按天滚动到 data/logs/）。requirements.txt 列出 DEV §2.1 所有依赖。.env.example 复制 DEV §11.1。

### T0.3 数据库初始化脚本与 ORM 模型

- 目标：定义第一阶段的所有表模型，能用脚本初始化空库。
- 前置依赖：T0.2
- 变更文件：
  - 新增：`backend/db/database.py`、`backend/db/models.py`、`scripts/init_db.py`
- 产出物：
  - `models.py` 包含 `Position`、`Watchlist`、`Rule`、`Alert`、`QuoteCache` 五个模型（字段见 DEV §4.1）
  - `database.py` 提供 SQLAlchemy 2.x 风格的 `engine`、`SessionLocal`、`get_db()` 依赖
  - `python scripts/init_db.py` 能创建 `data/stock.db`，并打印所有创建的表名
- 验证方式：
  - `python scripts/init_db.py`
  - `sqlite3 data/stock.db ".tables"` 列出 5 张表
  - `sqlite3 data/stock.db ".schema rules"` 字段与 DEV §4.1 对齐
- 预计工时：2h
- 执行提示：
  > 按 DEV §4.1 在 backend/db/models.py 定义 Position/Watchlist/Rule/Alert/QuoteCache。database.py 提供 engine（sqlite+pysqlite，路径取 settings.db_path）、SessionLocal、Base、get_db 依赖。scripts/init_db.py 调用 Base.metadata.create_all。索引按 DEV §4.1 末尾说明加。

### T0.4 前端基础骨架与 Ant Design

- 目标：Vite + React 18 + TypeScript + Ant Design 5 + React Router 6 + TanStack Query + Zustand + axios 全部接好，能起首页。
- 前置依赖：T0.1
- 变更文件：
  - 新增：`frontend/package.json`、`frontend/vite.config.ts`、`frontend/tsconfig.json`、`frontend/index.html`、`frontend/src/main.tsx`、`frontend/src/App.tsx`、`frontend/src/router/index.tsx`、`frontend/src/api/request.ts`、`frontend/src/api/queryClient.ts`、`frontend/src/stores/.gitkeep`、`frontend/src/hooks/.gitkeep`
- 产出物：
  - 依赖：react@18、react-dom@18、react-router-dom@6、antd@5、@ant-design/icons、@tanstack/react-query、zustand、axios、echarts、echarts-for-react、vite、typescript、@vitejs/plugin-react
  - `vite.config.ts` 配置 `server.proxy` 把 `/api` 转发到 `http://localhost:8000`
  - `App.tsx` 用 AntD 的 `<Layout>` 布局，左侧 `<Menu>` + 顶部 `<Header>` + 主内容区 `<Content>` 内嵌 `<Outlet />`
  - 路由表先全部用占位空组件（标题即可），路径与 DEV §10.1 一致
  - `api/request.ts` 封装 axios（baseURL `/api/v1`，统一响应拦截：`code === 0` 通过，否则 reject 出 `Error(msg)`）
  - `api/queryClient.ts` 创建 `QueryClient` 实例并通过 `QueryClientProvider` 注入到 `main.tsx`
  - `main.tsx` 顶层包 `<ConfigProvider locale={zhCN}>` 启用 AntD 中文 + `<RouterProvider router={router} />`
- 验证方式：
  - `cd frontend && pnpm install && pnpm dev`
  - 浏览器打开 `http://localhost:5173`，看到含侧边栏的布局
  - 点击左侧菜单各项，URL 变化、占位页切换
  - 浏览器控制台无 TS / React 报错
- 预计工时：3h
- 执行提示：
  > 用 Vite 创建 React + TS 项目（模板 `react-ts`）。装 antd@5、@ant-design/icons、@tanstack/react-query、zustand、react-router-dom@6、axios、echarts、echarts-for-react。App.tsx 用 antd `<Layout>` 布局：左侧 `<Menu mode="inline">` 列出 Dashboard/持仓/自选/规则/资讯/热门/设置（用 `useNavigate` 跳转），主区放 `<Outlet />`。router/index.tsx 用 `createBrowserRouter` 定义路由，路径按 DEV §10.1，组件先用 `const Placeholder = () => <div>占位</div>` 写占位。api/request.ts 用 `axios.create({ baseURL: '/api/v1' })`，响应拦截：`code !== 0` 则 `throw new Error(msg)`。api/queryClient.ts 导出 `new QueryClient({ defaultOptions: { queries: { staleTime: 10_000, retry: 1 } } })`。main.tsx 包 `<QueryClientProvider client={queryClient}><ConfigProvider locale={zhCN}><RouterProvider router={router} /></ConfigProvider></QueryClientProvider>`。vite.config.ts 配 proxy 把 /api 转 8000。

### T0.5 飞书推送最小验证脚本

- 目标：在写规则引擎前，先单独验证飞书 Webhook 通了，避免后期联调时出错难定位。
- 前置依赖：T0.2
- 变更文件：
  - 新增：`scripts/test_feishu.py`
  - 新增：`backend/notifier/__init__.py`、`backend/notifier/feishu.py`
- 产出物：
  - `feishu.py` 提供 `send_text(text: str)` 和 `send_card(card: dict)` 两个 async 函数
  - `test_feishu.py` 读 `.env` 里的 webhook，发一条文本"Stock Buddy 飞书联调测试"，再发一张极简卡片
- 验证方式：
  - 配置好 `.env` 中的 `FEISHU_WEBHOOK`
  - `python scripts/test_feishu.py`，飞书群里收到两条消息
- 预计工时：1h
- 执行提示：
  > 在 backend/notifier/feishu.py 写两个 async 函数 send_text/send_card，用 httpx 5s 超时，错误打日志返回 False。scripts/test_feishu.py 加载 .env，asyncio.run 调两个函数，输出成功/失败。

---

## 2. 阶段 1：P0 MVP

> 目标：完成 [PRD §4.1](./PRD.md#41-p0---mvp-必做第一阶段2-3-周) 全部功能。完成后能持仓盯盘、规则触发、飞书收到卡片、Web 看到详情。

### T1.1 数据源封装 - 实时行情与 K 线

- 目标：把 akshare 调用统一封装在 `data_source/` 下，业务层不直接 import akshare。
- 前置依赖：T0.3
- 变更文件：
  - 新增：`backend/data_source/__init__.py`、`backend/data_source/quote.py`、`backend/data_source/kline.py`、`backend/data_source/fundamental.py`、`backend/utils/helpers.py`
- 产出物：
  - `quote.py`：`fetch_spot_all() -> dict[code, QuoteDTO]`（一次拉所有 A 股）、`fetch_spot(code) -> QuoteDTO`
  - `kline.py`：`fetch_daily_kline(code, days=120) -> list[KlineDTO]`、`fetch_minute_kline(code, period='1') -> list[KlineDTO]`
  - `fundamental.py`：`fetch_individual_info(code) -> dict`
  - `helpers.py`：`@retry(max_attempts=3, backoff=2)` 装饰器
  - DTO 用 pydantic BaseModel 定义在 `schemas/quote.py`、`schemas/kline.py`
- 验证方式：
  - 写一个临时脚本 `scripts/test_data_source.py`：拉一次全量行情打印前 5 条；拉茅台日 K 打印最近 5 根；拉茅台基本面打印 PE/PB
  - 断网或返回为空时函数返回空集合而非抛异常
- 预计工时：3h
- 执行提示：
  > 在 backend/data_source/ 下封装 akshare：quote.py 用 stock_zh_a_spot_em；kline.py 用 stock_zh_a_hist；fundamental.py 用 stock_individual_info_em。所有接口包 @retry（utils/helpers.py 实现，最多 3 次指数退避，失败日志告警）。schemas/quote.py、kline.py 定义 pydantic DTO（字段：code/name/price/change_pct/volume/turnover；K 线 ohlcv+date）。新建 scripts/test_data_source.py 验证三个接口能跑通。

### T1.2 持仓 API（CRUD + 实时盈亏）

- 目标：完成 [DEV §5.2](./DEV.md#52-持仓-api) 全部接口。
- 前置依赖：T0.3, T1.1
- 变更文件：
  - 新增：`backend/schemas/position.py`、`backend/api/positions.py`、`backend/api/__init__.py`
  - 修改：`backend/main.py`（注册路由）
- 产出物：
  - 5 个接口全部通过：GET list / POST add / PUT update / DELETE / GET summary
  - list 接口在返回时附带：当前价、市值、浮盈金额、浮盈比例（实时从 `data_source.quote` 拉）
  - summary 返回：总成本、总市值、总浮盈金额、总浮盈比例、当日盈亏（基于今日开盘 vs 当前价）
  - 统一响应格式遵循 [DEV §5.1](./DEV.md#51-规范)
- 验证方式：
  - 用 `http://localhost:8000/docs` Swagger UI 调通五个接口
  - 添加一只持仓 → list 看到实时价 → summary 数字正确
- 预计工时：3h
- 执行提示：
  > 实现 backend/api/positions.py 完成 DEV §5.2 全部接口。schemas/position.py 定义 PositionCreate/PositionUpdate/PositionOut。list 接口要批量调 data_source.quote.fetch_spot_all 取价后计算盈亏（不要 N+1）。summary 内联在同模块。所有接口走统一响应：用 fastapi 的 Response 包装器或自定义 JSONResponse helper（return {"code":0,"msg":"ok","data":...}）。错误用 HTTPException 抛 code/msg。把 router 在 main.py 用 app.include_router 挂到 /api/v1。

### T1.3 自选股 API

- 目标：完成 [DEV §5.3](./DEV.md#53-自选股-api) 全部接口。
- 前置依赖：T1.2（沿用响应规范）
- 变更文件：
  - 新增：`backend/schemas/watchlist.py`、`backend/api/watchlist.py`
  - 修改：`backend/main.py`
- 产出物：3 个接口（GET 含实时行情，POST，DELETE）
- 验证方式：Swagger UI 跑通，加自选 → list 看到行情 → 删除
- 预计工时：1.5h
- 执行提示：
  > 实现 backend/api/watchlist.py 完成 DEV §5.3。POST 时唯一性约束（code 重复返回 4001）。GET 时批量取行情合并返回。

### T1.4 规则 API（CRUD + toggle）

- 目标：完成 [DEV §5.4](./DEV.md#54-规则-api) 全部接口。
- 前置依赖：T0.3
- 变更文件：
  - 新增：`backend/schemas/rule.py`、`backend/api/rules.py`
  - 修改：`backend/main.py`
- 产出物：
  - 5 个接口：GET list（含 `?code=` 和 `?enabled=` 过滤）、POST、PUT、PATCH toggle、DELETE
  - `params` 字段在出参时反序列化为 JSON 对象，入参时校验
  - 校验逻辑：根据 `rule_type` 校验 `params` 结构（用 pydantic discriminated union 或手写 validator）
- 验证方式：
  - 添加一条 `stop_loss` 规则，`params = {"pct": -5}`，list 返回正确
  - 提交一条 `rule_type=ma` 但 `params` 缺 `period` 的请求，返回 422
- 预计工时：3h
- 执行提示：
  > schemas/rule.py 用 discriminated union（按 rule_type 区分 StopLossParams/StopProfitParams/PriceParams/MaParams 等）。api/rules.py 完成 DEV §5.4 全部接口。toggle 接口只需切换 enabled 字段。

### T1.5 行情 API（实时/K 线/基本面）

- 目标：完成 [DEV §5.5](./DEV.md#55-行情-api) 中 P0 范围内的接口（资金流向放 P3）。
- 前置依赖：T1.1
- 变更文件：
  - 新增：`backend/api/quote.py`
  - 修改：`backend/main.py`
- 产出物：
  - GET `/quote/{code}`、GET `/quote/batch`、GET `/quote/{code}/kline`、GET `/quote/{code}/fundamental` 四个接口
  - kline 接口入参 `period`（daily/weekly/monthly）、`days`
- 验证方式：Swagger UI 调通四个接口；前端能拿到 K 线数据
- 预计工时：2h
- 执行提示：
  > 实现 backend/api/quote.py，直接调 data_source 下的封装。batch 接口接受 codes=600519,000001 用逗号切分。

### T1.6 调度器与交易时间判断

- 目标：APScheduler 跑起来，交易日盘中每 10 秒触发规则引擎任务。
- 前置依赖：T1.1
- 变更文件：
  - 新增：`backend/core/__init__.py`、`backend/core/scheduler.py`、`backend/core/market_clock.py`
  - 修改：`backend/main.py`（启动时拉起 scheduler，关闭时停）
- 产出物：
  - `market_clock.py`：`is_trading_now()` 判断当前是否 A 股交易时段（9:30-11:30 / 13:00-15:00，含交易日历，可先用简易版：节假日列表 + 周末判断，后期接 akshare `tool_trade_date_hist_sina`）
  - `scheduler.py`：用 APScheduler 的 `AsyncIOScheduler`，注册一个 `run_rule_engine` 任务，每 `settings.quote_interval` 秒一次
  - `main.py` 启动时 `scheduler.start()`，关闭 hook 中 `shutdown()`
  - 占位的 `core/rule_engine.py`：只打日志 `[rule_engine] tick` 即可（下个任务填实）
- 验证方式：
  - 启动 backend，盘中可看到日志 `[rule_engine] tick` 每 10 秒一条
  - 盘外启动，日志显示 `[rule_engine] skip: not in trading hours`
- 预计工时：3h
- 执行提示：
  > backend/core/market_clock.py 实现 is_trading_now()：先用硬编码周末判断+9:30-11:30/13:00-15:00 时段。core/scheduler.py 用 AsyncIOScheduler，注册任务调 rule_engine.run()。core/rule_engine.py 先写占位 async def run(): 检查 is_trading_now，盘中 log info "tick"，盘外 log debug "skip"。main.py 用 @app.on_event("startup") 启动 scheduler，shutdown 停止。

### T1.7 规则引擎主流程 + 上下文

- 目标：填实 `rule_engine.run()`，按 [DEV §6.1](./DEV.md#61-执行流程) 跑完整流程，但 Checker 还没注册（下个任务）。
- 前置依赖：T1.6, T1.2, T1.4
- 变更文件：
  - 修改：`backend/core/rule_engine.py`
  - 新增：`backend/core/checkers/__init__.py`、`backend/core/checkers/base.py`、`backend/core/deduper.py`
- 产出物：
  - `base.py`：`BaseChecker` 抽象类 + `CHECKERS` 注册表 + `@register` 装饰器（DEV §6.2）
  - `deduper.py`：`is_recently_alerted(rule_id, window_minutes)` 函数
  - `rule_engine.run()` 完整流程：盘中判断 → 收集监控 code → 批量拉行情 → 更新 quote_cache → 加载规则 → 调 CHECKERS → 触发去重 → 调用飞书 → 写 alerts
  - `core/checkers/context.py`：`CheckContext` 类（DEV §6.5）
- 验证方式：
  - 启动后端，盘中日志看到完整流程日志（拉行情 X 条 / 加载规则 Y 条 / 触发 Z 条）
  - 因为没有注册 Checker，触发数始终 0，但流程不报错
- 预计工时：3h
- 执行提示：
  > 按 DEV §6.1-§6.5 实现：core/checkers/base.py（BaseChecker + register + CHECKERS 字典）；core/checkers/context.py（CheckContext，持有 positions dict 和 kline_cache dict，提供 get_position/get_ma）；core/deduper.py（is_recently_alerted 查 Alert 表 30 分钟内是否已推送）；core/rule_engine.py 的 run() 串起完整流程。注意：批量拉行情用 data_source.quote.fetch_spot_all 一次性，按需取，不要每只调一次。

### T1.8 P0 四种规则 Checker 实现

- 目标：实现止损、止盈、价格、均线四种 Checker，按 [DEV §6.3](./DEV.md#63-checker-示例) 风格。
- 前置依赖：T1.7
- 变更文件：
  - 新增：`backend/core/checkers/stop_loss.py`、`stop_profit.py`、`price.py`、`ma.py`
  - 修改：`backend/core/checkers/__init__.py`（确保所有 checker 模块被 import，触发注册）
- 产出物：
  - 四个 Checker 都注册到 `CHECKERS`
  - 均线 Checker 从 `CheckContext.get_ma(code, period)` 取值（context 内部基于 kline 缓存计算）
- 验证方式：
  - 新增 `backend/tests/test_checkers.py`，对每种 Checker 写正/反两个用例（触发 / 不触发 / 边界），全部通过
  - 启动后端，手动加一条肯定会触发的规则（如某持仓股价格点位 `> 0.01`），盘中能看到日志 `[rule_engine] triggered: ...`
- 预计工时：4h
- 执行提示：
  > 按 DEV §6.3 风格实现 4 个 Checker，每个一个文件，文件末尾用 @register 注册。MA 计算从 context.get_ma 取（context 需要在创建时预加载所有相关 code 的最近 N 根日 K，N=max(规则中的 period)+5）。写 tests/test_checkers.py 用 pytest，每个 Checker 至少 3 个用例：触发、不触发、边界值。__init__.py 显式 import 4 个模块触发注册。

### T1.9 飞书卡片构造与触发推送

- 目标：规则触发后真的能推飞书卡片，跳转链接正确。
- 前置依赖：T0.5, T1.8
- 变更文件：
  - 修改：`backend/notifier/feishu.py`（增加 `build_alert_card`）
  - 修改：`backend/core/rule_engine.py`（触发后调 send_card 并写 alerts）
- 产出物：
  - `build_alert_card(stock_name, code, message, price, change_pct, web_base_url) -> dict`（DEV §7.2）
  - 推送成功/失败都写 `Alert` 表，`sent_success` 字段记录
  - 跳转 URL `{WEB_BASE_URL}/stock/{code}` 可点开 Web 详情页（即使是占位页）
- 验证方式：
  - 加一条必触发规则 → 盘中飞书收到卡片 → 卡片按钮跳到 Web
  - `sqlite3 data/stock.db "SELECT * FROM alerts ORDER BY sent_at DESC LIMIT 5"` 有记录
  - 30 分钟内同规则不再推（手动等 1 分钟内再次触发，应被去重）
- 预计工时：2h
- 执行提示：
  > 在 backend/notifier/feishu.py 加 build_alert_card（按 DEV §7.2 模板，根据 message 关键词或 rule_type 决定 template 颜色）。修改 rule_engine.run()：触发后先 is_recently_alerted 判断，未推过则调 send_card，再写 Alert 表（包括 sent_success）。注意时区：sent_at 用 datetime.now()（本地时间）。

### T1.10 触发记录 API

- 目标：完成 [DEV §5.6](./DEV.md#56-提醒-api) 接口。
- 前置依赖：T1.9
- 变更文件：
  - 新增：`backend/api/alerts.py`
  - 修改：`backend/main.py`
- 产出物：GET `/alerts?limit=50`、GET `/alerts/today`，返回时 JOIN rules 表带出规则类型与备注
- 验证方式：触发几条规则后调接口，返回结构完整
- 预计工时：1h
- 执行提示：
  > 实现 backend/api/alerts.py 两个接口，list 默认按 sent_at DESC，今日接口按 date(sent_at) = today() 过滤。返回时 JOIN Rule 拿到 rule_type 和 remark。

### T1.11 前端 - 持仓与自选页

- 目标：两个列表页能用，操作回路打通。
- 前置依赖：T0.4, T1.2, T1.3
- 变更文件：
  - 新增：`frontend/src/views/Positions.tsx`、`frontend/src/views/Watchlist.tsx`
  - 新增：`frontend/src/api/position.ts`、`frontend/src/api/watchlist.ts`
  - 新增：`frontend/src/stores/position.ts`、`frontend/src/stores/watchlist.ts`（Zustand，仅存少量 UI 状态如选中行、弹窗开关）
  - 新增：`frontend/src/components/StockSearch.tsx`（输入代码自动补全名称，调 `/quote/{code}` 拿名）
- 产出物：
  - 持仓页：AntD `<Table>` 显示代码/名称/持仓数量/成本价/当前价/市值/浮盈金额/浮盈比例；新增/编辑用 `<Modal>` + `<Form>`；删除用 `<Popconfirm>` 二次确认
  - 自选页：AntD `<Table>` 显示代码/名称/当前价/涨跌幅；添加用 StockSearch
  - 行情列轮询用 TanStack Query 的 `refetchInterval: 10_000`（自动随路由切换暂停 / 恢复）
  - 写操作（add/update/remove）用 `useMutation`，成功后 `queryClient.invalidateQueries` 触发刷新
- 验证方式：
  - 添加 1-2 只持仓、几只自选股
  - 行情列每 10 秒变化
  - 路由切走再切回数据正常
- 预计工时：5h
- 执行提示：
  > Positions.tsx 和 Watchlist.tsx 用 AntD `<Table>` + `<Modal>` + `<Form>`。数据用 `useQuery({ queryKey: ['positions'], queryFn, refetchInterval: 10_000 })`。Zustand store 只放 UI 状态（编辑中的行、弹窗开关），不放服务端数据。写操作用 `useMutation` + `queryClient.invalidateQueries(['positions'])`。StockSearch.tsx 用 AntD `<AutoComplete>`，输入 6 位代码后调 GET /quote/{code} 拿 name。错误用 `message.error` 弹出。

### T1.12 前端 - 规则管理页

- 目标：规则增删改 + 启用禁用 + 按股票筛选。
- 前置依赖：T1.4, T1.11
- 变更文件：
  - 新增：`frontend/src/views/Rules.tsx`、`frontend/src/api/rule.ts`
  - 新增：`frontend/src/components/RuleEditor.tsx`（核心组件，根据 rule_type 动态切表单）
- 产出物：
  - 列表：股票代码/名称/规则类型/参数描述/启用开关/操作
  - RuleEditor 支持 4 种类型：stop_loss/stop_profit（输入百分比）、price（运算符+价格）、ma（period+方向）
  - 启用开关用 AntD `<Switch>`，`onChange` 直接调 toggle 接口
  - 支持 `?code=600519` URL 参数预过滤（详情页跳过来用），用 `useSearchParams` 读取
- 验证方式：
  - 新增、编辑、删除四种类型规则都正常
  - 关闭启用开关后下一个调度周期不再触发该规则（日志可见）
- 预计工时：5h
- 执行提示：
  > Rules.tsx 用 AntD `<Table>`，操作列编辑用 `<Drawer>` 装 RuleEditor。RuleEditor 内部按 rule_type 用 JSX 条件渲染不同 `<Form.Item>`。params 提交时 JSON.stringify，回显时 JSON.parse。toggle 用 PATCH 直接调，无需弹窗（Switch 的 loading 态在 mutation pending 时打开）。

### T1.13 前端 - 个股详情页

- 目标：[PRD §4.1.5](./PRD.md#415-个股详情页基础版) 全部内容。
- 前置依赖：T1.5, T1.12
- 变更文件：
  - 新增：`frontend/src/views/StockDetail.tsx`
  - 新增：`frontend/src/components/KLineChart.tsx`
  - 新增：`frontend/src/api/quote.ts`
- 产出物：
  - 顶部行情区：名称、代码、当前价、涨跌幅（红涨绿跌）、量比、换手率、买卖盘前 5 档
  - K 线图：ECharts 蜡烛图 + MA5/10/20，可切日/周/月（用 echarts-for-react 的 `<ReactECharts />`）
  - 基本面卡片：PE/PB/ROE/总市值/流通市值（AntD `<Statistic>` / `<Descriptions>`）
  - 规则管理区：嵌入式列表显示该股所有规则 + 新增按钮（复用 RuleEditor）
  - 快速操作按钮：加自选、加持仓、设规则
  - 行情数据用 TanStack Query `refetchInterval: 5_000`
- 验证方式：
  - 访问 `/stock/600519` 全部模块正常渲染
  - K 线切换、规则增删都正常
  - 飞书卡片按钮点击能跳到此页
- 预计工时：6h
- 执行提示：
  > StockDetail.tsx 顶部用 AntD `<Row>` + `<Col>` 三栏。KLineChart.tsx 抄 ECharts 官网 candlestick 示例（DEV §10.3 链接），用 echarts-for-react 包装；叠加 MA 线作为额外 series。规则区抽出 `<RuleListByCode code="600519" />` 子组件，内部复用 RuleEditor。快速操作按钮组用 AntD `<Space>` + `<Button>`。5 秒轮询通过 useQuery 的 `refetchInterval: 5_000`，组件卸载时自动停止，无需手动清理。

### T1.14 前端 - 仪表盘

- 目标：[PRD §4.1.6](./PRD.md#416-仪表盘) 内容。
- 前置依赖：T1.10, T1.11
- 变更文件：
  - 新增：`frontend/src/views/Dashboard.tsx`
  - 新增：`frontend/src/api/alert.ts`
- 产出物：
  - 顶部三张总览卡片：今日盈亏、总市值、总浮盈（AntD `<Card>` + `<Statistic>`）
  - 今日触发列表（调 `/alerts/today`）
  - 自选股涨跌幅 TOP（自选股列表按 change_pct 排序前 5 涨、前 5 跌）
  - 10 秒轮询（多个 useQuery 并发，TanStack Query 自动去重相同 queryKey）
- 验证方式：
  - 首页打开数据完整
  - 触发规则后能在"今日触发"区看到
- 预计工时：3h
- 执行提示：
  > Dashboard.tsx 用 AntD `<Row gutter>` + `<Col span={8}>` 顶部三卡，下方左右栏分别放今日触发表格和自选异动表格。三个数据源各自用 useQuery，不要 Promise.all 手写（让 Query 各管各的）。

### T1.15 P0 联调与验收

- 目标：跑完 [PRD §9.1](./PRD.md#91-第一阶段-mvp-验收) 全部验收项。
- 前置依赖：T1.1 ~ T1.14
- 变更文件：根据联调发现的问题修复（不限定）
- 产出物：
  - `docs/CHANGELOG.md`（新增）记录 P0 完成情况
  - `backend/tests/` 单测全绿
  - PRD §9.1 验收表打勾
- 验证方式：
  - 持续运行 1 个完整交易日，飞书有真实触发记录，无崩溃
  - 同规则 30 分钟内无重复推送（人工对照 alerts 表）
- 预计工时：4h（含 bug 修复）
- 执行提示：
  > 按 docs/PRD.md §9.1 逐条验收：每条不通过的记到 docs/CHANGELOG.md 的 Known Issues。跑 pytest backend/tests/ 全绿。手动盘中观察 1 个交易日，记录是否有崩溃/漏推/误推。

---

## 3. 阶段 2：P1 资讯

> 目标：完成 [PRD §4.2](./PRD.md#42-p1---第二阶段资讯与详情完善2-3-周)。让个股详情页有资讯 Tab，持仓股出公告能立即收到飞书提醒。

### T2.1 资讯数据库扩展

- 目标：建 news、announcements 表。
- 前置依赖：T1.15
- 变更文件：
  - 修改：`backend/db/models.py`（新增 News、Announcement 模型，字段见 DEV §4.2）
  - 新增：`scripts/migrate_p1.py`（用 `Base.metadata.create_all` 增量创建）
- 产出物：两张新表，索引：`(published_at DESC)`、`(related_codes)` 上的全文索引可选
- 验证方式：跑迁移脚本，`.tables` 多出两张表
- 预计工时：1h

### T2.2 资讯采集器（新闻 / 公告 / 研报 / 龙虎榜）

- 目标：四类数据源都能拉，按 [PRD §4.2.1](./PRD.md#421-资讯采集) 的频率调度。
- 前置依赖：T2.1
- 变更文件：
  - 新增：`backend/data_source/announcement.py`、`backend/data_source/research.py`、`backend/data_source/lhb.py`、`backend/data_source/news_crawler.py`
  - 修改：`backend/core/scheduler.py`（注册四个定时任务）
- 产出物：
  - 每个采集器提供 `fetch_recent(since: datetime) -> list[NewsDTO]`
  - 入库时按 `(source, source_id)` 去重
- 验证方式：
  - 各采集器跑一次，对应表有数据
  - 等待一个调度周期，新数据进库
- 预计工时：6h（爬虫部分易踩坑）
- 执行提示：
  > 公告/研报/龙虎榜尽量用 akshare 现成接口（stock_notice_report / stock_research_report_em / stock_lhb_detail_em）。新闻需要爬东方财富/新浪：先实现东方财富个股新闻接口（也走 akshare 的 stock_news_em），不行再上爬虫。所有采集器统一签名 fetch_recent(since)，scheduler 调度时记录上次成功时间。

### T2.3 实体识别与标签

- 目标：从新闻标题/正文识别股票代码与公司名，自动写 related_codes 和 tags。
- 前置依赖：T2.2
- 变更文件：
  - 新增：`backend/core/news_enricher.py`
  - 修改：`backend/core/scheduler.py`（采集完触发 enrich）
- 产出物：
  - 简易匹配：维护一份 `code -> name` 字典（启动时从 akshare 拉全 A 股名单到 SQLite 缓存表 `stock_basic`），用关键词匹配
  - 标签先用规则版：标题含「利好/利空/中性」「业绩/公告/政策」等关键词打标
  - 重要度 1-5：先按规则给（标题含「停牌/退市/亏损」=5；含「分红/回购」=4；其他默认 2）
- 验证方式：
  - 跑一批新闻进库 → 抽样 10 条，related_codes 准确率 > 80%
- 预计工时：4h
- 执行提示：
  > 启动时建 stock_basic 表（code/name/pinyin），从 akshare ak.stock_zh_a_spot_em 拉一次。news_enricher.py 实现 extract_codes(text) 用 Aho-Corasick 或简单 in 匹配。tag 用关键词规则版即可，不上 LLM（留到 P3）。

### T2.4 资讯 API

- 目标：完成 [DEV §5.7](./DEV.md#57-后期-apip1p2p3) 中 news 相关接口。
- 前置依赖：T2.3
- 变更文件：
  - 新增：`backend/schemas/news.py`、`backend/api/news.py`
  - 修改：`backend/main.py`
- 产出物：GET list（支持 code/type/limit 过滤）、GET detail、POST star、POST note
- 验证方式：Swagger 调通
- 预计工时：2h

### T2.5 前端 - 全局资讯中心 + 个股资讯 Tab

- 目标：[PRD §4.2.2](./PRD.md#422-资讯关联与展示) 内容。
- 前置依赖：T2.4
- 变更文件：
  - 新增：`frontend/src/views/News.tsx`
  - 修改：`frontend/src/views/StockDetail.tsx`（加资讯 Tab，用 AntD `<Tabs>`）
  - 新增：`frontend/src/api/news.ts`
- 产出物：
  - 全局：筛选条（持仓/自选/全部、利好/利空/中性、来源）+ 列表 + 详情抽屉
  - 个股 Tab：该股相关资讯列表
  - 收藏星标、笔记编辑
- 验证方式：能筛选、能加星、能写笔记
- 预计工时：4h

### T2.6 重要资讯飞书推送

- 目标：[PRD §4.2.3](./PRD.md#423-重要资讯推送)。
- 前置依赖：T2.3, T1.9
- 变更文件：
  - 新增：`backend/core/news_pusher.py`
  - 修改：`backend/core/scheduler.py`
- 产出物：
  - 资讯入库 + enrich 后，若 importance >= 4 且 related_codes 命中持仓/自选 → 推飞书卡片
  - 推送防重复：news.id 维度，永不重推
- 验证方式：手动插入一条重要新闻 + 命中自选股 → 飞书收到
- 预计工时：2h

### T2.7 资讯收藏与笔记表

- 目标：把收藏与笔记拆到独立行为表（避免污染 news 主表，便于扩展）。
- 前置依赖：T2.4
- 变更文件：评估后决定是否需要拆表；若 P1 暂不拆，本任务标记为"延后"
- 预计工时：1h（评估为主）
- 备注：T2.4 已经在 news 表上用 user_starred / user_note 字段实现，本任务作为可选优化保留

### T2.8 P1 联调与验收

- 目标：完成 P1 闭环验收。
- 前置依赖：T2.1 ~ T2.7
- 变更文件：根据问题修复
- 产出物：CHANGELOG 更新；个股详情资讯 Tab + 全局资讯中心 + 重要资讯推送 全部可用
- 验证方式：持续运行 2 个交易日，资讯采集无中断、推送精准
- 预计工时：3h

---

## 4. 阶段 3：P2 热门榜

> 目标：完成 [PRD §4.3](./PRD.md#43-p2---第三阶段热门榜单1-2-周)。

### T3.1 热门数据库与采集

- 目标：建 hot_rank 表 + 热度采集器。
- 前置依赖：T2.8
- 变更文件：
  - 修改：`backend/db/models.py`（新增 HotRank 模型）
  - 新增：`backend/data_source/hot_rank.py`
  - 修改：`backend/core/scheduler.py`
- 产出物：
  - 表结构按 DEV §4.3
  - 采集器：盘中每 5 分钟拉一次 akshare `stock_hot_rank_em`，写快照
  - 板块热度用 `stock_board_concept_hist_em` 等接口
- 验证方式：跑 1 小时后表里有 12 条快照
- 预计工时：3h

### T3.2 热度合成（1h / 今日 / 昨日 / 7日）

- 目标：基于原始快照计算综合热度榜。
- 前置依赖：T3.1
- 变更文件：新增 `backend/core/hot_aggregator.py`
- 产出物：
  - 综合热度 = 涨幅 + 成交额排名 + 龙虎榜上榜 + 东方财富人气榜
  - 提供 `get_hot_rank(period, top_n)` 函数，结果直接从快照实时合成（无需另存）
- 验证方式：四个 period 各能返回前 50 名，与东方财富肉眼对照基本一致
- 预计工时：3h

### T3.3 热门榜 API + 持续热门标记

- 目标：完成 GET `/api/v1/hot?period=` 接口，附带"连续 N 天上榜"标识。
- 前置依赖：T3.2
- 变更文件：新增 `backend/api/hot.py`
- 产出物：接口 + 标记字段 `consecutive_days`
- 验证方式：Swagger 调通
- 预计工时：2h

### T3.4 前端 - 热门页

- 目标：[PRD §4.3](./PRD.md#43-p2---第三阶段热门榜单1-2-周) 全部 UI。
- 前置依赖：T3.3
- 变更文件：新增 `frontend/src/views/Hot.tsx`、`frontend/src/api/hot.ts`
- 产出物：
  - tab 切换四种周期 + 概念板块
  - 表格列：排名/代码/名称/涨跌幅/成交额/主力净流入/概念/连续上榜天数/操作（一键加自选）
- 验证方式：四个 tab 数据正常，加自选闭环
- 预计工时：3h

### T3.5 P2 联调与验收

- 目标：完成 P2 验收。
- 前置依赖：T3.1 ~ T3.4
- 预计工时：2h

---

## 5. 阶段 4：P3 高级规则 + AI

> 目标：完成 [PRD §4.4](./PRD.md#44-p3---第四阶段高级规则与-ai2-周)。

### T4.1 资金流与分钟 K 线数据源

- 目标：补齐 P3 规则所需的数据接口。
- 前置依赖：T3.5
- 变更文件：
  - 新增：`backend/data_source/money_flow.py`
  - 修改：`backend/data_source/kline.py`（确保 minute kline 可用，且有缓存）
  - 新增：行情接口 `GET /quote/{code}/money_flow`
- 验证方式：接口返回主力净流入金额
- 预计工时：2h

### T4.2 高级 Checker（量价 / 分时 / 资金流）

- 目标：完成 [PRD §4.4.1](./PRD.md#441-高级规则) 5 种 Checker。
- 前置依赖：T4.1
- 变更文件：新增 `backend/core/checkers/volume.py`、`intraday.py`、`money_flow.py`，单测同步
- 产出物：5 种 Checker 注册到 CHECKERS
- 验证方式：单测全绿；前端 RuleEditor 增加对应表单分支
- 预计工时：5h

### T4.3 前端 - RuleEditor 扩展

- 目标：高级规则可视化编辑。
- 前置依赖：T4.2
- 变更文件：修改 `frontend/src/components/RuleEditor.tsx`
- 预计工时：2h

### T4.4 AI 客户端与 Prompt 缓存

- 目标：封装 Anthropic SDK 调用，启用 prompt 缓存。
- 前置依赖：T3.5
- 变更文件：新增 `backend/ai/__init__.py`、`backend/ai/client.py`、`backend/ai/prompts.py`
- 产出物：
  - `client.analyze_stock(context: dict) -> str` 异步函数
  - 默认模型 `claude-sonnet-4-6`，系统 prompt 启用 `cache_control: ephemeral`（DEV §9.3）
  - prompts.py 集中存放模板（个股分析 / 资讯摘要 / 复盘）
- 验证方式：单元测试调用一次，返回不为空；日志可见 cache 命中率（第二次调用 input tokens 显著下降）
- 预计工时：3h

### T4.5 个股 AI 分析接口与前端入口

- 目标：完成 [PRD §4.4.2 P3-06](./PRD.md#442-ai-分析)。
- 前置依赖：T4.4
- 变更文件：
  - 新增：`backend/api/ai.py`
  - 修改：`frontend/src/views/StockDetail.tsx`（加"AI 分析"按钮 + AntD `<Drawer>` 展示结果）
- 产出物：POST `/api/v1/ai/analyze`（body: `{code}`）后端组装数据调 LLM 返回 Markdown
- 验证方式：详情页点按钮，几秒内出分析结果
- 预计工时：3h

### T4.6 资讯摘要与复盘日报

- 目标：完成 P3-07 / P3-08 / P3-09。
- 前置依赖：T4.4
- 变更文件：
  - 修改：`backend/core/news_enricher.py`（长资讯触发 AI 摘要写回 news.ai_summary）
  - 新增：`backend/core/daily_report.py`（每日 15:30 调度）
  - 修改：`backend/core/scheduler.py`
- 产出物：
  - 资讯详情显示 AI 摘要
  - 每个交易日 15:30 飞书收到当日复盘卡片（持仓表现 / 触发规则汇总 / 明日关注）
- 验证方式：手动触发一次复盘任务，飞书收到完整卡片
- 预计工时：3h

### T4.7 P3 联调与验收

- 目标：完成 P3 验收。
- 前置依赖：T4.1 ~ T4.6
- 预计工时：2h

---

## 6. 任务通用模板（速查）

```
### T<阶段>.<序号> 任务名
- 目标：
- 前置依赖：
- 变更文件：
- 产出物：
- 验证方式：
- 预计工时：
- 执行提示：（可粘贴给 Claude Code 的提示词）
```

每个任务遵守的硬性约束：
1. 不修改任务列出范围外的文件。
2. 不引入未在 DEV §2 列出的依赖；如必须新增，先单开一个任务讨论。
3. 不跳过验证步骤直接进入下一个任务。
4. 不动既有数据库表的字段定义；如需变更，新建迁移脚本而非改 `init_db.py`。

---

## 7. 验收检查表

### 7.1 阶段 0 完成判定

- [ ] `python backend/main.py` 启动成功，`/health` 返回 ok
- [ ] `pnpm --dir frontend dev` 启动成功，浏览器看到布局
- [ ] `python scripts/init_db.py` 后 `data/stock.db` 含 5 张表
- [ ] `python scripts/test_feishu.py` 飞书收到测试消息

### 7.2 阶段 1 完成判定

参照 [PRD §9.1](./PRD.md#91-第一阶段-mvp-验收) 全部勾选。

### 7.3 阶段 2 完成判定

- [ ] 个股详情页"资讯"Tab 显示该股近 30 条
- [ ] 全局 `/news` 页可按持仓/自选/利好/利空筛选
- [ ] 持仓股出公告 5 分钟内飞书收到
- [ ] 资讯采集器连续运行 1 个交易日无中断

### 7.4 阶段 3 完成判定

- [ ] 4 种周期热门榜均能展示
- [ ] 连续上榜天数标识准确
- [ ] 一键加自选闭环

### 7.5 阶段 4 完成判定

- [ ] 5 种高级 Checker 单测全绿
- [ ] 个股 AI 分析 5 秒内返回
- [ ] 收盘 15:30 飞书收到复盘日报

---

## 8. 常见陷阱与规避

| 陷阱 | 触发场景 | 规避 |
|---|---|---|
| akshare 接口字段名变更 | 升级 akshare 版本后跑挂 | DTO 映射集中在 `data_source/`，单点修改；`requirements.txt` 锁版本 |
| pandas DataFrame 直接返 API | 序列化失败或字段不稳定 | 始终在 `data_source/` 出口转 DTO，不让 DataFrame 流出 |
| APScheduler 任务重叠 | 上一轮规则引擎未跑完下一轮启动 | 给关键任务加 `max_instances=1, coalesce=True` |
| 同步阻塞拖慢调度 | akshare 同步调用阻塞 event loop | 用 `asyncio.to_thread` 或 `run_in_executor` 包装 |
| 时区混乱 | datetime 既有 naive 又有 aware | 全项目统一用 naive 本地时间（Asia/Shanghai），不混 UTC |
| 飞书 webhook 限流 | 同一秒多条触发 | 推送串行化（一个 asyncio.Queue 消费）+ 30 分钟去重 |
| K 线缓存击穿 | 启动后第一轮所有股票都拉日 K | 启动时预热：扫一遍持仓/自选/有规则的 code 拉 K 线入缓存 |
| 前端轮询泄漏 | 路由切换后 setInterval 没清 | 优先用 TanStack Query 的 `refetchInterval`（卸载自动停）；必须用 `setInterval` 时在 `useEffect` 里 return cleanup |
| 规则 params 校验缺失 | 前端传错 JSON 后端崩 | schemas 用 discriminated union 强校验，错误回 4xx |
| LLM 调用阻塞 API | analyze 接口同步等 LLM | 接口全程 async；前端用 loading 状态等 |
| 节假日判断错 | 元旦/春节当天调度仍跑 | `market_clock` 至少接入 akshare `tool_trade_date_hist_sina` 校验交易日 |
| 飞书卡片 URL 在手机端打不开 | WEB_BASE_URL 写成 localhost | 配 `.env` 时写局域网 IP；外网访问考虑内网穿透或 Tauri 后再说 |

---

## 9. 与其它文档的引用关系

```
PRD.md ──定义需求──┐
                  ├──→ PLAN.md（本文件，编排任务，可执行）
DEV.md ──定义方案──┘
```

- 本文档**不重复** PRD 的需求描述与 DEV 的实现细节，遇到问题先查那两份。
- 本文档**只增加**任务粒度、依赖关系、验收方式、执行提示词。

---

## 10. 后续维护

- 每完成一个任务，在本文档对应位置打勾 `- [x]`（或在 CHANGELOG 中记录）
- 发现任务拆得太粗 / 太细，可在评审后调整，但保持编号稳定
- 阶段间发现新功能需求，先回写到 PRD，再回到本文档拆任务，避免直接动代码
