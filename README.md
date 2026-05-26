# Stock Buddy

> 个人短线交易者专属的一站式工具：持仓盯盘 + 规则化提醒 + 个股全维度信息 + 市场热度追踪。

## 项目定位

整合分散的看盘工具，通过 **Web 端操作 + 飞书机器人推送**，做到"信息一处汇总，提醒主动到达"。

仅供个人自用，不对外提供服务，不做荐股。

## 技术栈

- **后端**：Python 3.11+ / FastAPI / SQLite / APScheduler / akshare
- **前端**：React 18 / Vite / TypeScript / Ant Design 5 / TanStack Query / Zustand / ECharts
- **通知**：飞书自定义机器人
- **AI**：Claude API（claude-sonnet-4-6）

## 目录结构

```
stock-buddy/
├── docs/          # 文档（PRD.md / DEV.md）
├── backend/       # FastAPI 后端
├── frontend/      # React 前端
├── data/          # 运行时数据（数据库、日志）
└── scripts/       # 辅助脚本
```

## 文档导航

- 产品需求：[docs/PRD.md](./docs/PRD.md)
- 开发文档：[docs/DEV.md](./docs/DEV.md)
- 执行计划：[docs/PLAN.md](./docs/PLAN.md)

## 当前状态

📝 **规划阶段** - 需求与架构文档已完成，开发未启动。

## 开发路线图

| 阶段 | 内容 | 周期 |
|---|---|---|
| 第一阶段 | 持仓管理 + 规则引擎 + 飞书推送 + 个股详情基础版 | 2-3 周 |
| 第二阶段 | 资讯采集（新闻/公告/研报/龙虎榜）+ 资讯中心 | 2-3 周 |
| 第三阶段 | 热门榜单 + 板块热度 + 高级规则 + AI 分析 | 2-3 周 |
| 第四阶段 | 复盘日报、Tauri 桌面端、交易日志 | 按需 |

## 快速开始（开发启动后填充）

```bash
# 后端
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python main.py

# 前端
cd frontend
pnpm install
pnpm dev
```

## License

个人项目，未授权他人使用。
