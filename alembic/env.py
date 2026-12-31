from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context
from app.core.config import settings
from app.db.models import Base

# Alembic 配置对象，用于读取 .ini 文件中的配置。
config = context.config

# 数据库连接串从 .env 配置读取，避免把密码写进 alembic.ini。
config.set_main_option("sqlalchemy.url", settings.database_url)

# 根据配置文件初始化 Python 日志系统。
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 将模型的元数据交给 Alembic，供 autogenerate 自动生成迁移使用。
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """以离线模式执行迁移。

    离线模式只使用数据库 URL，不创建 Engine，也不需要真正连接数据库；
    迁移过程会输出对应的 SQL。
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """以在线模式执行迁移。

    在线模式会创建 Engine 并连接数据库，将迁移实际应用到当前数据库。
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()