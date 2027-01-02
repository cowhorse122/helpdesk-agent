import re
from dataclasses import dataclass

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")


@dataclass(frozen=True)
class MarkdownSection:
    """Markdown 中的一个标题及其正文。"""

    heading: str
    body: str


def _split_long_text(text: str, max_chars: int, overlap: int) -> list[str]:
    """把超长文本按滑动窗口切开。"""
    step = max(1, max_chars - overlap)
    chunks: list[str] = []

    for start in range(0, len(text), step):
        part = text[start:start + max_chars].strip()
        if part:
            chunks.append(part)
        if start + max_chars >= len(text):
            break

    return chunks


def _split_body(body: str, max_chars: int, overlap: int) -> list[str]:
    """优先按段落合并，单个段落过长时再滑动切分。"""
    paragraphs = [
        part.strip()
        for part in re.split(r"\n\s*\n", body)
        if part.strip()
    ]
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        if len(paragraph) > max_chars:
            if current:
                chunks.append(current)
                current = ""
            chunks.extend(_split_long_text(paragraph, max_chars, overlap))
            continue

        if not current:
            current = paragraph
        elif len(current) + 2 + len(paragraph) <= max_chars:
            current = f"{current}\n\n{paragraph}"
        else:
            chunks.append(current)
            tail = current[-overlap:] if overlap else ""
            candidate = f"{tail}\n\n{paragraph}".strip() if tail else paragraph
            current = candidate if len(candidate) <= max_chars else paragraph

    if current:
        chunks.append(current)

    return chunks


def _iter_sections(text: str) -> list[MarkdownSection]:
    """按 Markdown 标题切出章节。"""
    sections: list[MarkdownSection] = []
    current_heading = ""
    current_lines: list[str] = []

    for line in text.splitlines():
        if _HEADING_RE.match(line.strip()):
            if current_lines:
                body = "\n".join(current_lines).strip()
                if body:
                    sections.append(MarkdownSection(current_heading, body))
            current_heading = line.strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        body = "\n".join(current_lines).strip()
        if body:
            sections.append(MarkdownSection(current_heading, body))

    return sections


def chunk_markdown(
    text: str,
    max_chars: int = 700,
    overlap: int = 80,
) -> list[str]:
    """按 Markdown 标题切块，并在章节过长时继续切分。"""
    if max_chars <= 0:
        raise ValueError("max_chars 必须大于 0")
    if overlap < 0 or overlap >= max_chars:
        raise ValueError("overlap 必须大于等于 0 且小于 max_chars")

    chunks: list[str] = []

    for section in _iter_sections(text):
        prefix = f"{section.heading}\n\n" if section.heading else ""
        body_limit = max_chars - len(prefix)

        if body_limit <= 0:
            raise ValueError("max_chars 太小，无法容纳标题")

        body_overlap = min(overlap, body_limit - 1)

        for body_chunk in _split_body(section.body, body_limit, body_overlap):
            chunk = f"{prefix}{body_chunk}".strip()
            if chunk:
                chunks.append(chunk)

    return chunks