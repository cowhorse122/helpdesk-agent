from types import SimpleNamespace

import pytest

from app.core.config import settings
from app.rag.embedder import embed_text, embed_texts


class FakeEmbeddings:
    """模拟 OpenAI embeddings 接口。"""

    def __init__(self, reverse: bool = True, wrong_dim: bool = False) -> None:
        self.calls: list[dict] = []
        self.reverse = reverse
        self.wrong_dim = wrong_dim

    def _make_vector(self, text: str) -> list[float]:
        if self.wrong_dim:
            return [0.0, 0.0, 0.0]
        return [float(len(text))] + [0.0] * (settings.embedding_dim - 1)

    def create(self, *, model: str, input: list[str]):
        self.calls.append({"model": model, "input": input})

        data = [
            SimpleNamespace(
                index=index,
                embedding=self._make_vector(text),
            )
            for index, text in enumerate(input)
        ]

        if self.reverse:
            data.reverse()

        return SimpleNamespace(data=data)


class FakeClient:
    """模拟 OpenAI 客户端。"""

    def __init__(self, reverse: bool = True, wrong_dim: bool = False) -> None:
        self.embeddings = FakeEmbeddings(reverse=reverse, wrong_dim=wrong_dim)


def install_fake_client(monkeypatch, *, reverse: bool = True, wrong_dim: bool = False):
    fake_client = FakeClient(reverse=reverse, wrong_dim=wrong_dim)
    monkeypatch.setattr("app.rag.embedder._get_client", lambda: fake_client)
    return fake_client


def test_embed_texts_returns_vectors_in_order(monkeypatch):
    """即使接口乱序返回，结果也应按输入顺序排列。"""
    fake_client = install_fake_client(monkeypatch, reverse=True)

    vectors = embed_texts(["a", "bb", "ccc"])

    assert [vector[0] for vector in vectors] == [1.0, 2.0, 3.0]
    assert len(fake_client.embeddings.calls) == 1
    assert fake_client.embeddings.calls[0]["model"] == settings.embedding_model


def test_embed_texts_batches_requests(monkeypatch):
    """5 条文本、batch_size=2 时应分成 2、2、1 三次请求。"""
    fake_client = install_fake_client(monkeypatch)

    vectors = embed_texts(["a", "bb", "ccc", "dddd", "eeeee"], batch_size=2)

    assert len(vectors) == 5
    assert [len(call["input"]) for call in fake_client.embeddings.calls] == [2, 2, 1]


def test_embed_texts_rejects_wrong_dimension(monkeypatch):
    """接口返回的向量维度不对时，应抛出 ValueError。"""
    install_fake_client(monkeypatch, wrong_dim=True)

    with pytest.raises(ValueError, match="向量维度不匹配"):
        embed_texts(["测试文本"])


def test_embed_texts_empty_texts_do_not_create_client(monkeypatch):
    """空列表应直接返回空列表，不应创建 API 客户端。"""

    def fail_get_client():
        raise AssertionError("空输入不应创建 API 客户端")

    monkeypatch.setattr("app.rag.embedder._get_client", fail_get_client)

    assert embed_texts([]) == []


def test_embed_texts_rejects_invalid_batch_size():
    """batch_size 小于等于 0 时应报错。"""
    with pytest.raises(ValueError, match="batch_size"):
        embed_texts(["测试文本"], batch_size=0)


def test_embed_text_returns_one_vector(monkeypatch):
    """embed_text 应返回单条文本的向量。"""
    install_fake_client(monkeypatch)

    vector = embed_text("测试")

    assert len(vector) == settings.embedding_dim
    assert vector[0] == 2.0