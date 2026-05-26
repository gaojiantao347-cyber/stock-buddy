# Stock Buddy - 开发文档（DEV）

> 版本：v1.0
> 创建日期：2026-05-21
> 负责人：gaojiantao
> 文档定位：定义"怎么做"，需求边界见 [PRD.md](./PRD.md)

---

## 1. 技术架构总览

### 1.1 架构图

```
┌─────────────────────────────────────────────────────────┐
│                        用户                              │
└────────────┬──────────────────────────┬─────────────────┘
             │                          │
     ┌───────▼────────┐         ┌───────▼────────┐
     │   Web 前端     │         │  飞书机器人     │
     │ React 18+Vite  │         │  自定义机器人   │
     │ Ant Design 5   │         │  + 卡片消息     │
     │ ECharts        │         │                │
     └───────┬────────┘         └───────┬────────┘
             │ HTTP/REST                │ Webhook
             └───────────┬──────────────┘
                         │
              ┌──────────▼───────────┐
              │   FastAPI 后端服务    │
              │  (单进程，本地运行)    │
              │                       │
              │ ┌─────┐ ┌──────────┐ │
              │ │ API │ │ 调度器    │ │
              │ │ 层  │ │APScheduler│ │
              │ └──┬──┘ └─────┬────┘ │
              │    │          │      │
              │ ┌──▼──────────▼────┐ │
              │ │   业务核心层       │ │
              │ │ 规则引擎/数据采集  │ │
              │ │ AI 分析/资讯关联   │ │
              │ └──────────┬───────┘ │
              └────────────┼─────────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   ┌────▼────┐      ┌──────▼──────┐     ┌────▼─────┐
   │ akshare │      │  SQLite     │     │ Claude   │
   │ + 爬虫  │      │  数据库      │     │ API      │
   └─────────┘      └─────────────┘     └──────────┘
```

### 1.2 模块职责

| 模块 | 职责 |
|---|---|
| Web 前端 | 用户交互、数据可视化、配置管理 |
| 飞书机器人 | 主动通知、快捷查询入口、卡片跳转 |
| FastAPI 后端 | REST API、调度任务、规则引擎 |
| 数据采集 | akshare 封装、资讯爬虫 |
| 规则引擎 | 加载规则、检查触发、防重复推送 |
| 通知层 | 飞书卡片构造与推送 |
| AI 模块 | Claude API 调用与 Prompt 管理 |
| SQLite | 本地持久化 |

---

## 2. 技术栈

### 2.1 后端

| 类别 | 选型 | 版本 | 用途 |
|---|---|---|---|
| 语言 | Python | 3.11+ | 主语言 |
| Web 框架 | FastAPI | 最新稳定 | REST API |
| ASGI 服务器 | Uvicorn | 最新 | 运行 FastAPI |
| ORM | SQLAlchemy 2.x | 最新 | 数据库 ORM |
| 数据库 | SQLite | 内置 | 数据持久化 |
| 任务调度 | APScheduler | 3.x | 定时任务 |
| 行情数据 | akshare | 最新 | A 股数据 |
| HTTP | httpx | 最新 | 异步 HTTP（飞书推送、爬虫） |
| 数据处理 | pandas | 最新 | 行情数据处理（akshare 默认返回） |
| AI | anthropic | 最新 | Claude API SDK |
| 日志 | loguru | 最新 | 简洁日志 |
| 环境变量 | python-dotenv | 最新 | .env 文件加载 |

### 2.2 前端

| 类别 | 选型 | 用途 |
|---|---|---|
| 框架 | React 18 + Hooks | 主框架 |
| 构建 | Vite | 极速构建 |
| 语言 | TypeScript | 类型安全，IDE 提示与重构更可靠 |
| UI 组件 | Ant Design 5 | 表格、表单、对话框 |
| 图表 | ECharts 5 | K 线图、分时图 |
| 路由 | React Router 6 | 单页路由（`createBrowserRouter`） |
| 状态管理 | Zustand | 轻量全局状态（UI / 偏好） |
| 数据请求 | TanStack Query v5 | 服务端数据缓存 / 轮询 / 失效 |
| HTTP | axios | 底层请求库（被 TanStack Query 包装） |

### 2.3 工具与部署

| 类别 | 选型 |
|---|---|
| 包管理（后端） | pip + requirements.txt |
| 包管理（前端） | pnpm（比 npm 快） |
| 部署 | 本地直接运行（后期可选 Docker Compose） |
| 进程守护 | Windows 任务计划程序 / NSSM（可选） |
| 桌面端（后期） | Tauri |

---

## 3. 项目目录结构

```
stock-buddy/
├── docs/                          # 文档
│   ├── PRD.md                     # 需求文档
│   ├── DEV.md                     # 开发文档（本文件）
│   └── API.md                     # API 文档（后期生成）
│
├── backend/                       # 后端
│   ├── main.py                    # 入口
│   ├── config.py                  # 配置加载
│   ├── .env.example               # 环境变量模板
│   │
│   ├── db/                        # 数据库
│   │   ├── __init__.py
│   │   ├── database.py            # SQLite 连接
│   │   └── models.py              # ORM 模型
│   │
│   ├── schemas/                   # Pydantic 数据校验
│   │   ├── position.py
│   │   ├── rule.py
│   │   └── ...
│   │
│   ├── api/                       # REST API 路由
│   │   ├── __init__.py
│   │   ├── positions.py
│   │   ├── watchlist.py
│   │   ├── rules.py
│   │   ├── quote.py
│   │   ├── alerts.py
│   │   ├── news.py                # P1
│   │   ├── hot.py                 # P2
│   │   └── ai.py                  # P3
│   │
│   ├── core/                      # 业务核心
│   │   ├── __init__.py
│   │   ├── scheduler.py           # 调度入口
│   │   ├── market_clock.py        # 交易时间判断
│   │   ├── rule_engine.py         # 规则引擎主循环
│   │   ├── checkers/              # 规则检查器（每种一个文件）
│   │   │   ├── __init__.py
│   │   │   ├── base.py
│   │   │   ├── stop_loss.py
│   │   │   ├── stop_profit.py
│   │   │   ├── price.py
│   │   │   ├── ma.py
│   │   │   ├── volume.py          # P3
│   │   │   ├── intraday.py        # P3
│   │   │   └── money_flow.py      # P3
│   │   └── deduper.py             # 防重复推送
│   │
│   ├── data_source/               # 数据源封装
│   │   ├── __init__.py
│   │   ├── quote.py               # 实时行情
│   │   ├── kline.py               # K线
│   │   ├── fundamental.py         # 基本面
│   │   ├── announcement.py        # 公告
│   │   ├── research.py            # 研报
│   │   ├── lhb.py                 # 龙虎榜
│   │   ├── news_crawler.py        # 新闻爬虫 P1
│   │   └── hot_rank.py            # 热门榜 P2
│   │
│   ├── notifier/                  # 通知
│   │   ├── __init__.py
│   │   └── feishu.py              # 飞书卡片
│   │
│   ├── ai/                        # AI 模块（P3）
│   │   ├── __init__.py
│   │   ├── client.py              # Claude 客户端（带 prompt 缓存）
│   │   └── prompts.py             # Prompt 模板
│   │
│   ├── utils/                     # 工具
│   │   ├── logger.py
│   │   └── helpers.py
│   │
│   ├── tests/                     # 单元测试
│   │   └── ...
│   │
│   └── requirements.txt
│
├── frontend/                      # 前端
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── package.json
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── router/
│   │   │   └── index.tsx          # createBrowserRouter 路由表
│   │   ├── stores/                # Zustand store
│   │   │   ├── position.ts
│   │   │   └── watchlist.ts
│   │   ├── api/                   # 后端 API 封装
│   │   │   ├── request.ts         # axios 实例
│   │   │   ├── queryClient.ts     # TanStack Query 客户端
│   │   │   ├── position.ts
│   │   │   └── ...
│   │   ├── hooks/                 # 自定义 hooks
│   │   │   └── useQuotePolling.ts
│   │   ├── views/                 # 页面
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Positions.tsx
│   │   │   ├── Watchlist.tsx
│   │   │   ├── StockDetail.tsx
│   │   │   ├── Rules.tsx
│   │   │   ├── News.tsx           # P1
│   │   │   ├── Hot.tsx            # P2
│   │   │   └── Settings.tsx
│   │   ├── components/            # 公共组件
│   │   │   ├── StockSearch.tsx
│   │   │   ├── KLineChart.tsx
│   │   │   ├── RuleEditor.tsx
│   │   │   └── ...
│   │   └── assets/
│   └── public/
│
├── data/                          # 运行时数据（gitignore）
│   ├── stock.db                   # SQLite
│   └── logs/                      # 日志
│
├── scripts/                       # 辅助脚本
│   ├── init_db.py                 # 初始化数据库
│   └── test_feishu.py             # 测试飞书推送
│
├── .gitignore
├── README.md
└── LICENSE
```

---

## 4. 数据库设计

### 4.1 表结构（第一阶段）

#### positions（持仓）

| 字段 | 类型 | 说明 |
|---|---|---|
| id | INTEGER PK AUTOINCREMENT | |
| code | TEXT NOT NULL | 股票代码，如 `600519` |
| name | TEXT | 股票名称（冗余存，便于显示） |
| shares | INTEGER NOT NULL | 持仓数量（股） |
| cost_price | REAL NOT NULL | 成本价 |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

#### watchlist（自选股）

| 字段 | 类型 | 说明 |
|---|---|---|
| id | INTEGER PK | |
| code | TEXT UNIQUE NOT NULL | |
| name | TEXT | |
| created_at | TIMESTAMP | |

#### rules（规则）

| 字段 | 类型 | 说明 |
|---|---|---|
| id | INTEGER PK | |
| code | TEXT NOT NULL | 股票代码 |
| rule_type | TEXT NOT NULL | 规则类型枚举 |
| params | TEXT NOT NULL | JSON 字符串，规则参数 |
| enabled | INTEGER DEFAULT 1 | 0/1 |
| remark | TEXT | 用户备注 |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

**rule_type 枚举**：

```
stop_loss      止损
stop_profit    止盈
price          价格点位
ma             均线突破/跌破
volume_break   放量突破（P3）
volume_shrink  缩量回踩（P3）
intraday_surge 分时拉升（P3）
intraday_drop  分时跳水（P3）
money_inflow   主力净流入（P3）
money_outflow  主力净流出（P3）
```

**params 示例**：

```jsonc
// stop_loss
{ "pct": -5 }

// stop_profit
{ "pct": 10 }

// price
{ "op": "<", "price": 1650.00 }

// ma
{ "period": 5, "direction": "break_down" }  // break_up / break_down

// intraday_surge（P3）
{ "minutes": 5, "pct": 3 }

// money_inflow（P3）
{ "amount_wan": 5000 }
```

#### alerts（触发日志）

| 字段 | 类型 | 说明 |
|---|---|---|
| id | INTEGER PK | |
| rule_id | INTEGER FK | |
| code | TEXT | |
| trigger_price | REAL | |
| message | TEXT | 触发说明 |
| sent_success | INTEGER | 0/1 飞书是否推送成功 |
| sent_at | TIMESTAMP | |

索引：`(rule_id, sent_at DESC)` 用于防重复查询

#### quote_cache（行情缓存）

| 字段 | 类型 | 说明 |
|---|---|---|
| code | TEXT PK | |
| name | TEXT | |
| price | REAL | 当前价 |
| change_pct | REAL | 涨跌幅 |
| volume | INTEGER | 成交量 |
| turnover | REAL | 成交额 |
| data | TEXT | 完整行情 JSON |
| updated_at | TIMESTAMP | |

### 4.2 第二阶段新增

#### news（资讯）

| 字段 | 类型 | 说明 |
|---|---|---|
| id | INTEGER PK | |
| source | TEXT | 来源：eastmoney/sina/cls |
| source_id | TEXT | 来源 ID（去重用） |
| title | TEXT | |
| content | TEXT | 正文 |
| url | TEXT | 原文链接 |
| published_at | TIMESTAMP | 发布时间 |
| related_codes | TEXT | JSON 数组，关联股票代码 |
| tags | TEXT | JSON 数组，[利好/利空/中性, 公司/行业/政策] |
| importance | INTEGER | 1-5 重要度 |
| ai_summary | TEXT | AI 摘要 |
| user_starred | INTEGER | 用户是否收藏 |
| user_note | TEXT | 用户笔记 |
| created_at | TIMESTAMP | |

#### announcements（公告）

字段类似 news，单独表便于管理。

### 4.3 第三阶段新增

#### hot_rank（热门快照）

| 字段 | 类型 | 说明 |
|---|---|---|
| id | INTEGER PK | |
| period | TEXT | 1h/today/yesterday/7d |
| code | TEXT | |
| name | TEXT | |
| rank | INTEGER | 排名 |
| change_pct | REAL | |
| turnover | REAL | |
| net_inflow | REAL | |
| concepts | TEXT | JSON：所属概念 |
| snapshot_at | TIMESTAMP | 快照时间 |

索引：`(period, snapshot_at DESC, rank)`

---

## 5. REST API 设计

### 5.1 规范

- 统一前缀：`/api/v1/`
- 统一响应：

```json
{
  "code": 0,
  "msg": "ok",
  "data": { ... }
}
```

- 错误响应：

```json
{
  "code": 4001,
  "msg": "股票代码不存在",
  "data": null
}
```

### 5.2 持仓 API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/v1/positions | 获取所有持仓 + 实时盈亏 |
| POST | /api/v1/positions | 添加持仓 |
| PUT | /api/v1/positions/{id} | 修改持仓 |
| DELETE | /api/v1/positions/{id} | 删除持仓 |
| GET | /api/v1/positions/summary | 持仓总览（总成本/总市值/盈亏） |

### 5.3 自选股 API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/v1/watchlist | 自选列表（含实时行情） |
| POST | /api/v1/watchlist | 加自选 |
| DELETE | /api/v1/watchlist/{id} | 删自选 |

### 5.4 规则 API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/v1/rules | 查询规则（支持 ?code=、?enabled=） |
| POST | /api/v1/rules | 添加规则 |
| PUT | /api/v1/rules/{id} | 修改规则 |
| PATCH | /api/v1/rules/{id}/toggle | 启用/禁用 |
| DELETE | /api/v1/rules/{id} | 删除规则 |

### 5.5 行情 API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/v1/quote/{code} | 单股实时行情 |
| GET | /api/v1/quote/batch?codes=600519,000001 | 批量行情 |
| GET | /api/v1/quote/{code}/kline?period=daily&days=120 | K 线数据 |
| GET | /api/v1/quote/{code}/fundamental | 基本面 |
| GET | /api/v1/quote/{code}/money_flow | 资金流向 |

### 5.6 提醒 API

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/v1/alerts?limit=50 | 触发历史 |
| GET | /api/v1/alerts/today | 今日触发 |

### 5.7 后期 API（P1/P2/P3）

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/v1/news?code=&type=&limit= | 资讯列表 |
| GET | /api/v1/news/{id} | 资讯详情 |
| POST | /api/v1/news/{id}/star | 收藏 |
| POST | /api/v1/news/{id}/note | 加笔记 |
| GET | /api/v1/hot?period=1h | 热门榜 |
| POST | /api/v1/ai/analyze | AI 分析（body 含 code） |

---

## 6. 规则引擎设计

### 6.1 执行流程

```
APScheduler 触发（每 10 秒）
        │
        ├─ 检查是否盘中
        │   不是 → 跳过
        │
        ├─ 收集监控股票（持仓 + 自选 + 有规则的）
        │
        ├─ 批量拉取行情（akshare 一次拉所有）
        │
        ├─ 更新 quote_cache
        │
        ├─ 加载所有 enabled 规则
        │
        ├─ 遍历规则，调用对应 Checker
        │
        ├─ 触发 → 防重复检查（30 分钟窗口）
        │
        ├─ 通过 → 调用飞书推送
        │
        └─ 写 alerts 表
```

### 6.2 Checker 抽象

```python
# core/checkers/base.py
from abc import ABC, abstractmethod

class BaseChecker(ABC):
    rule_type: str

    @abstractmethod
    def check(self, rule, quote, context) -> tuple[bool, str | None]:
        """返回 (是否触发, 触发说明)"""
        pass

# 注册表
CHECKERS = {}

def register(checker_cls):
    CHECKERS[checker_cls.rule_type] = checker_cls()
    return checker_cls
```

### 6.3 Checker 示例

```python
# core/checkers/stop_loss.py
@register
class StopLossChecker(BaseChecker):
    rule_type = 'stop_loss'

    def check(self, rule, quote, context):
        params = json.loads(rule.params)
        threshold = params['pct']  # 如 -5

        position = context.get_position(rule.code)
        if not position:
            return False, None

        current_pct = (quote.price - position.cost_price) / position.cost_price * 100
        if current_pct <= threshold:
            return True, f"止损触发：当前 {current_pct:+.2f}% (阈值 {threshold}%)"
        return False, None
```

### 6.4 防重复推送

```python
def is_recently_alerted(rule_id: int, window_minutes: int = 30) -> bool:
    cutoff = datetime.now() - timedelta(minutes=window_minutes)
    exists = db.query(Alert)\
        .filter(Alert.rule_id == rule_id, Alert.sent_at >= cutoff)\
        .first()
    return exists is not None
```

### 6.5 上下文（Context）设计

避免每个 Checker 重复查数据库：

```python
class CheckContext:
    def __init__(self, positions, kline_cache):
        self.positions = {p.code: p for p in positions}
        self.kline_cache = kline_cache

    def get_position(self, code):
        return self.positions.get(code)

    def get_ma(self, code, period):
        # 从 kline_cache 算 MA
        ...
```

---

## 7. 飞书集成

### 7.1 接入方式

**自定义机器人 Webhook**（最简单，第一阶段用）：

1. 飞书群 → 设置 → 群机器人 → 添加自定义机器人
2. 拿到 Webhook URL，配置到 `.env`
3. 不需要应用、不需要 OAuth

后期如需机器人接收指令（如 `/p` 查询持仓），再升级到**飞书开放平台应用机器人**。

### 7.2 卡片消息结构

参考飞书官方文档：https://open.feishu.cn/document/

**示例：规则触发卡片**

```python
def build_alert_card(stock_name, code, message, price, change_pct, web_base_url):
    return {
        "msg_type": "interactive",
        "card": {
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"🔔 {stock_name} ({code})"
                },
                "template": "red" if change_pct < 0 else "green"
            },
            "elements": [
                {
                    "tag": "div",
                    "fields": [
                        {
                            "is_short": True,
                            "text": {
                                "tag": "lark_md",
                                "content": f"**当前价**\n¥{price}"
                            }
                        },
                        {
                            "is_short": True,
                            "text": {
                                "tag": "lark_md",
                                "content": f"**涨跌幅**\n{change_pct:+.2f}%"
                            }
                        }
                    ]
                },
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": f"**触发**：{message}"
                    }
                },
                {
                    "tag": "action",
                    "actions": [
                        {
                            "tag": "button",
                            "text": {"tag": "plain_text", "content": "查看详情"},
                            "url": f"{web_base_url}/stock/{code}",
                            "type": "primary"
                        }
                    ]
                }
            ]
        }
    }
```

### 7.3 推送逻辑

```python
async def send_feishu_card(card: dict) -> bool:
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            resp = await client.post(FEISHU_WEBHOOK, json=card)
            return resp.json().get("StatusCode") == 0
        except Exception as e:
            logger.error(f"飞书推送失败: {e}")
            return False
```

### 7.4 卡片类型规划

| 场景 | 模板色 | 备注 |
|---|---|---|
| 止损 | red | 红色头部 |
| 止盈 | green | 绿色头部 |
| 价格触发 | orange | |
| 重要资讯（P1） | yellow | |
| 复盘日报（P3） | blue | |

---

## 8. 数据采集

### 8.1 akshare 关键接口

| 用途 | 接口 | 频率 |
|---|---|---|
| 实时行情 | `ak.stock_zh_a_spot_em()` | 盘中 10 秒 |
| 单股实时 | `ak.stock_bid_ask_em(symbol=...)` | 按需 |
| 日 K | `ak.stock_zh_a_hist(symbol=..., period="daily")` | 每日缓存 |
| 分钟 K | `ak.stock_zh_a_hist_min_em(symbol=...)` | 按需 |
| 基本面 | `ak.stock_individual_info_em(symbol=...)` | 每日 |
| 公告 | `ak.stock_notice_report(...)` | 每 15 分钟 |
| 龙虎榜 | `ak.stock_lhb_detail_em(...)` | 每日收盘后 |
| 资金流 | `ak.stock_individual_fund_flow(...)` | 盘中 1 分钟 |
| 热度榜 | `ak.stock_hot_rank_em()` | 盘中 5 分钟 |

### 8.2 数据获取策略

| 类型 | 策略 |
|---|---|
| 实时行情 | 盘中 10 秒一次，写入 quote_cache |
| 历史 K 线 | 每日盘后拉一次，缓存到 SQLite |
| MA 计算 | 基于本地 K 线缓存计算，不每次调接口 |
| 基本面 | 每日一次 |
| 资讯 | 按各自频率（10 分钟到 1 小时） |

### 8.3 容错

- 所有数据源调用包装重试装饰器（最多 3 次，指数退避）
- 失败写日志，不影响其他股票
- 关键失败（如所有行情都拉不到）通过飞书告警

```python
@retry(max_attempts=3, backoff=2)
def fetch_spot_all():
    return ak.stock_zh_a_spot_em()
```

---

## 9. AI 模块（P3）

### 9.1 使用场景

| 场景 | Prompt 类型 |
|---|---|
| 个股盘面分析 | 喂入行情+资金+新闻，输出分析 |
| 资讯摘要 | 长新闻 → 1 句话摘要 |
| 复盘日报生成 | 当日数据 → 复盘文字 |

### 9.2 模型选择

- 默认：`claude-sonnet-4-6`（性价比最高）
- 复杂复盘：`claude-opus-4-7`（按需）

### 9.3 Prompt 缓存

频繁调用的系统 prompt 启用缓存（5 分钟 TTL，节省 90% 输入成本）：

```python
from anthropic import Anthropic

client = Anthropic()

response = client.messages.create(
    model="claude-sonnet-4-6",
    max_tokens=1024,
    system=[
        {
            "type": "text",
            "text": SYSTEM_PROMPT_LONG,  # 长的系统 prompt
            "cache_control": {"type": "ephemeral"}
        }
    ],
    messages=[{"role": "user", "content": user_input}]
)
```

### 9.4 Prompt 模板（个股分析）

```
你是资深 A 股短线交易分析师。

【约束】
1. 不给买卖建议，只指出"值得关注的点"和"需要警惕的风险"
2. 只基于下方数据分析，不编造信息
3. 输出格式严格按要求

【数据】
股票：{name} ({code})
当前价：{price}  涨跌幅：{change_pct}%
今日换手率：{turnover_rate}%  量比：{volume_ratio}
今日资金流向：主力净流入 {net_inflow}万
最近 5 日资金累计：{recent_flow}
今日 K 线形态：{kline_pattern}
最新公告：{announcements}
最新研报：{research}
所属板块今日：{sector_perf}

【输出格式】
1. 当前态势（1 句话，强势/弱势/震荡）
2. 关键观察点（2-3 条）
3. 风险提示（1-2 条）
```

---

## 10. 前端实现要点

### 10.1 路由设计

```tsx
import { createBrowserRouter } from 'react-router-dom'

export const router = createBrowserRouter([
  { path: '/', element: <Dashboard /> },
  { path: '/positions', element: <Positions /> },
  { path: '/watchlist', element: <Watchlist /> },
  { path: '/stock/:code', element: <StockDetail /> },
  { path: '/rules', element: <Rules /> },
  { path: '/news', element: <News /> },          // P1
  { path: '/hot', element: <Hot /> },            // P2
  { path: '/settings', element: <Settings /> },
])
```

### 10.2 数据刷新策略

| 页面 | 策略 |
|---|---|
| 仪表盘 | 10 秒轮询 |
| 持仓页 | 10 秒轮询 |
| 自选页 | 10 秒轮询 |
| 个股详情 | 5 秒轮询（聚焦时） |
| 规则页 | 不轮询，操作后手动刷新 |

后期可考虑改成 WebSocket（不强需）。

### 10.3 K 线图（ECharts）

ECharts 官方 K 线示例可直接抄：
https://echarts.apache.org/examples/zh/editor.html?c=candlestick-sh-2015

需要做的封装：
- 切换日/周/月 K
- 叠加 MA5/10/20
- 标记规则触发点（可选）

---

## 11. 配置管理

### 11.1 .env 文件

```ini
# 数据库
DB_PATH=./data/stock.db

# 飞书
FEISHU_WEBHOOK=https://open.feishu.cn/open-apis/bot/v2/hook/xxxxx

# Claude API
ANTHROPIC_API_KEY=sk-ant-xxxxx
CLAUDE_MODEL=claude-sonnet-4-6

# Web 基础 URL（飞书卡片跳转用）
WEB_BASE_URL=http://localhost:5173

# 行情刷新间隔（秒）
QUOTE_INTERVAL=10

# 防重复推送窗口（分钟）
ALERT_DEDUP_MINUTES=30

# 日志级别
LOG_LEVEL=INFO
```

### 11.2 .env.example 入 Git，.env 不入 Git

---

## 12. 部署与运行

### 12.1 本地开发启动

```bash
# 后端
cd backend
python -m venv venv
.\venv\Scripts\activate  # Windows
pip install -r requirements.txt
python scripts/init_db.py  # 首次初始化
python main.py             # 启动后端，监听 8000

# 前端（新窗口）
cd frontend
pnpm install
pnpm dev                   # 启动前端，监听 5173
```

### 12.2 浏览器访问

`http://localhost:5173`

### 12.3 后台常驻运行（Windows）

**方案 A：任务计划程序**
- 创建任务：开机后启动 `backend/start.bat` 和 `frontend/start.bat`

**方案 B：NSSM 注册为服务**
```bash
nssm install StockBuddyBackend "python.exe" "D:\Users\gaojiantao\project\stock-buddy\backend\main.py"
```

**方案 C：Tauri 桌面端（后期）**
打包成单 exe，桌面端自动管理后端进程。

### 12.4 电脑休眠问题

短线提醒要求电脑盘中不休眠：

- 电源选项 → 永不进入睡眠（盘中时段）
- 或安装 caffeine-like 软件防休眠

---

## 13. 日志与监控

### 13.1 日志

使用 loguru，按天分文件：

```python
from loguru import logger

logger.add(
    "data/logs/app_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    level="INFO"
)
```

### 13.2 关键日志点

- 调度器每轮启动/结束
- 行情拉取成功/失败
- 规则触发
- 飞书推送结果
- 异常堆栈

### 13.3 健康检查（后期）

后期可加一个 `/health` 接口，返回：
- 调度器是否运行
- 最后一次行情更新时间
- 飞书推送成功率
- 数据库连接

---

## 14. 测试策略

### 14.1 必须测的

| 模块 | 测试方式 |
|---|---|
| 规则 Checker | 单元测试（pytest），覆盖触发/不触发/边界 |
| 防重复推送 | 单元测试 |
| 数据源封装 | mock akshare，验证字段映射 |
| API | 集成测试（pytest + httpx） |

### 14.2 不深入做的

- 前端 E2E（个人项目，手动测试足够）

---

## 15. 分阶段开发计划

### 15.1 第一阶段（MVP，2-3 周）

详见 PRD §4.1，对应代码模块：

| 周 | 任务 | 工时 |
|---|---|---|
| 第 1 周 | 后端骨架、SQLite、akshare 封装、持仓/自选/规则 CRUD、飞书推送 | 10-15h |
| 第 2 周 | 规则引擎、止盈止损/价格/均线 checker、React 前端基础页 | 15-20h |
| 第 3 周 | 个股详情页、K 线图、仪表盘、联调与 bug 修复 | 10-15h |

### 15.2 第二阶段（资讯，2-3 周）

- 资讯采集（新闻/公告/研报/龙虎榜）
- 资讯关联（实体识别）
- 资讯中心 + 个股详情资讯 Tab
- 重要资讯飞书推送

### 15.3 第三阶段（热门 + 高级规则，2-3 周）

- 热门榜单（1h/今日/昨日/7日）
- 板块热度
- 量价/分时/资金流规则
- AI 个股分析

### 15.4 第四阶段（按需）

- 复盘日报
- Tauri 桌面端
- 交易日志与胜率统计

---

## 16. 关键决策记录（ADR）

### ADR-001：选 React 而非 Vue

- **背景**：原方案曾因「作者不擅长前端」选 Vue 3 + Element Plus，2026-05-21 决策反转
- **决策**：React 18 + TypeScript + Ant Design 5 + TanStack Query + Zustand
- **理由**：
  - React 生态在 TS 上的工具链与类型推导更成熟，IDE 重构更安全
  - Ant Design 5 对「重业务表格 / 表单」场景的覆盖度与 Element Plus 持平，中文文档完整
  - TanStack Query 对盘中轮询、缓存失效、并发请求去重有原生支持，省掉手写轮询逻辑
  - Tauri 后期套壳对 React/Vue 中立，不影响远期方案

### ADR-002：选 SQLite 而非 Postgres

- **背景**：个人单用户使用
- **决策**：SQLite
- **理由**：零运维、文件即数据库、性能足够

### ADR-003：第一阶段不上桌面端

- **背景**：用户希望最终是桌面端
- **决策**：先做 Web，稳定后用 Tauri 套壳
- **理由**：套壳是套 Web 页面，先稳定 Web 内核更高效

### ADR-004：免费数据源起步

- **背景**：短线对实时性敏感
- **决策**：akshare 起步（3-15 秒延迟）
- **理由**：先验证产品价值，必要时升级 tushare pro（200-500 元/年）

### ADR-005：飞书机器人选自定义 Webhook

- **背景**：第一阶段只需推送
- **决策**：自定义机器人 Webhook
- **理由**：5 分钟接入，不需要应用注册；后期需要交互再升级

---

## 17. 风险与缓解（开发视角）

| 风险 | 等级 | 缓解 |
|---|---|---|
| akshare 接口变更 | 中 | 抽象数据源接口，单点修改 |
| 爬虫被反爬 | 中 | 模拟浏览器、降频、备用源 |
| MA 计算性能 | 低 | K 线本地缓存，增量更新 |
| 规则数量膨胀导致检查慢 | 低 | 按 code 分组、并发检查 |
| 飞书 webhook 速率限制 | 低 | 推送队列 + 防重复 |

---

## 18. 参考资料

- akshare 文档：https://akshare.akfamily.xyz/
- 飞书机器人文档：https://open.feishu.cn/document/client-docs/bot-v3/add-custom-bot
- FastAPI 文档：https://fastapi.tiangolo.com/
- React 文档：https://react.dev/
- React Router：https://reactrouter.com/
- Ant Design：https://ant.design/index-cn
- TanStack Query：https://tanstack.com/query/latest
- Zustand：https://zustand.docs.pmnd.rs/
- ECharts：https://echarts.apache.org/
- Anthropic API：https://docs.anthropic.com/

---

## 19. 附录：第一周可立即开工的事项清单

- [ ] 安装 Python 3.11+
- [ ] 安装 Node.js 20+ 与 pnpm
- [ ] 创建飞书自定义机器人，拿到 Webhook URL
- [ ] 申请 Claude API Key（非首周必须）
- [ ] 整理初始持仓清单（代码/数量/成本价）
- [ ] 列出每只持仓初始想配的止盈止损比例
- [ ] 决定盘中电脑是否常开
