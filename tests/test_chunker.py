import pytest

from app.rag.chunker import chunk_markdown


def test_chunk_markdown_keeps_section_headings():
    """按 Markdown 标题切块时，每个块保留自己的标题。"""
    text = (
        "# 员工手册\n\n"
        "## 第一章\n\n"
        "这是第一章正文。\n\n"
        "## 第二章\n\n"
        "这是第二章正文。"
    )

    chunks = chunk_markdown(text)

    assert len(chunks) == 2
    assert chunks[0].startswith("## 第一章")
    assert chunks[1].startswith("## 第二章")


def test_chunk_markdown_limits_chunk_length():
    """章节过长时应继续切块，并且每块不超过 max_chars。"""
    text = "# 标题\n\n" + "甲" * 300

    chunks = chunk_markdown(text, max_chars=60, overlap=10)

    assert len(chunks) > 1
    assert all(len(chunk) <= 60 for chunk in chunks)


def test_chunk_markdown_supports_overlap():
    """相邻的滑动窗口应保留 overlap 指定的重叠内容。"""
    text = "甲" * 100

    chunks = chunk_markdown(text, max_chars=30, overlap=10)

    assert len(chunks) >= 2
    assert chunks[0][-10:] == chunks[1][:10]


def test_chunk_markdown_empty_text():
    """空文档不应产生任何切块。"""
    assert chunk_markdown("") == []


def test_chunk_markdown_rejects_invalid_overlap():
    """overlap 大于等于 max_chars 时应直接报错。"""
    with pytest.raises(ValueError):
        chunk_markdown("测试文本", max_chars=50, overlap=50)