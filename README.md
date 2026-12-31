# HelpDesk Agent · 企业智能服务台

员工用自然语言查制度、办业务的企业内部服务台 Agent：
RAG 答制度、工具调用办业务、敏感操作人工确认，全程权限控制与审计。

## 状态

v0.1 开发中 — M0 项目骨架

## 技术栈

- Python 3.11 · FastAPI · LangGraph
- PostgreSQL 16 + pgvector · Redis
- Docker Compose

## 快速开始

```bash
pip install -e ".[dev]"
copy .env.example .env
docker compose up -d
uvicorn app.main:app --reload
```

## 文档

- [PRD](docs/PRD.md)