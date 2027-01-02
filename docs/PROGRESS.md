# 项目进度（PROGRESS）

> 最近更新：2027-01-01 ｜ 状态：M2 进行中（RAG · 文档切块与入库完成）

## 一句话

能**答制度、办业务、会求助、留痕迹**的企业内部服务台 Agent。

## 技术栈

Python 3.11 · FastAPI · LangGraph · PostgreSQL 16 + pgvector · Redis · SQLAlchemy + Alembic · Pydantic v2 · pytest · Docker Compose · LLM 走 OpenAI 兼容协议（阿里云百炼）

## 里程碑（按天算，合计 120 天）

| 里程碑 | 预算 | 内容 |
|---|---|---|
| M1 底座 | 8 天 | FastAPI 骨架 · 配置 · Postgres/pgvector · 数据模型 · Alembic 迁移 |
| M2 RAG | 25 天 | 文档切分 → embedding → 入库 → 检索 → `/chat` 带引用 |
| M3 Agent | 28 天 | LangGraph 意图路由 · 工具调用 · HITL 人工确认 |
| M4 企业级 | 18 天 | RBAC 权限过滤 · 越权拦截 100% · 审计日志 · 前端页面 |
| M5 交付 | 11 天 | 100 条评测集 · 自动评测 · Docker 一键起 · Demo 视频 · README |
| 缓冲/加码 | 30 天 | 扩评测集 · rerank · 多轮上下文 · 简历 · 复盘稿 |

## 已完成

- M0 项目骨架（FastAPI `/health`、`/docs`）
- 依赖安装（`pip install -e ".[dev]"`）
- Docker Compose：`helpdesk-postgres`（pgvector/pgvector:pg16，5432）、`helpdesk-redis`（redis:7-alpine，6379）
- `.env.example` 与配置约定
- `app/core/config.py`（pydantic-settings 读取 .env）
- `app/db/session.py`（SQLAlchemy engine / SessionLocal / get_db）
- `app/db/models.py`（users / tickets / leave_balances / audit_logs / knowledge_chunks）
- Alembic 初始化与首版迁移（`e9157d3f942c`），已执行到 PostgreSQL
- pgvector 扩展 1.0.0，`knowledge_chunks.embedding` 为 1024 维向量

## 进行中 / 下一步

- [x] 提交配置层（`.env.example`、`app/core/config.py`、`docker-compose.yml`）
- [x] `app/db/session.py`（SQLAlchemy engine / SessionLocal / get_db）
- [x] `app/db/models.py`（knowledge_chunks / users / tickets / leave_balances / audit_logs）
- [x] Alembic 迁移
- [x] pgvector 扩展与 1024 维向量列
- [x] `data/docs/` 虚拟公司制度文档
- [x] `app/rag/chunker.py`（Markdown 按标题切块）
- [x] `app/rag/embedder.py`（批量 embedding，1024 维）
- [x] `scripts/ingest_docs.py`（切分 → embedding → 入库）
- [ ] `app/rag/retriever.py`（top-k 检索）
- [ ] `/chat`（RAG + 引用）
- [ ] `data/eval/eval_set.jsonl`（100 条）
- [ ] LangGraph 意图路由 / 工具调用 / HITL / RBAC / 审计日志

## 本地开发

```powershell
docker compose up -d          # 起 postgres + redis
uvicorn app.main:app --reload # 起服务
pytest                        # 跑测试
```

环境变量见 `.env.example`，复制成 `.env` 填自己的 Key（`.env` 不入库）。
