from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """全局配置：自动从 .env 读取。"""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # ── 应用 ──
    app_env: str = "dev"
    log_level: str = "INFO"

    # ── 大模型（阿里云百炼，OpenAI 兼容）──
    llm_base_url: str = ""
    llm_api_key: str = ""
    llm_model: str = ""

    # ── 向量化（Embedding）──
    embedding_base_url: str = ""
    embedding_api_key: str = ""
    embedding_model: str = ""
    embedding_dim: int = 1024

    # ── 依赖服务 ──
    database_url: str = "postgresql+psycopg://helpdesk:helpdesk@localhost:5432/helpdesk"
    redis_url: str = "redis://localhost:6379/0"


settings = Settings()