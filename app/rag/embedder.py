from openai import OpenAI

from app.core.config import settings


def _get_client() -> OpenAI:
    """创建 OpenAI 兼容客户端。"""
    if not settings.embedding_base_url:
        raise RuntimeError("未配置 EMBEDDING_BASE_URL")
    if not settings.embedding_api_key:
        raise RuntimeError("未配置 EMBEDDING_API_KEY")
    if not settings.embedding_model:
        raise RuntimeError("未配置 EMBEDDING_MODEL")

    return OpenAI(
        api_key=settings.embedding_api_key,
        base_url=settings.embedding_base_url,
    )


def embed_texts(texts: list[str], batch_size: int = 10) -> list[list[float]]:
    """把文本列表分批转换为向量列表。"""
    if batch_size <= 0:
        raise ValueError("batch_size 必须大于 0")
    if not texts:
        return []

    client = _get_client()
    embeddings: list[list[float]] = []

    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]

        response = client.embeddings.create(
            model=settings.embedding_model,
            input=batch,
        )

        ordered = sorted(response.data, key=lambda item: item.index)

        if len(ordered) != len(batch):
            raise ValueError(
                f"接口返回数量不匹配：输入 {len(batch)} 条，返回 {len(ordered)} 条"
            )

        for item in ordered:
            vector = list(item.embedding)

            if len(vector) != settings.embedding_dim:
                raise ValueError(
                    f"向量维度不匹配：期望 {settings.embedding_dim}，实际 {len(vector)}"
                )

            embeddings.append(vector)

    return embeddings


def embed_text(text: str) -> list[float]:
    """把单条文本转换为向量。"""
    vectors = embed_texts([text])
    return vectors[0]


