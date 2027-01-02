import json
from pathlib import Path

from sqlalchemy import delete, func, select

from app.db.models import KnowledgeChunk
from app.db.session import SessionLocal
from app.rag.chunker import chunk_markdown
from app.rag.embedder import embed_texts


ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "data" / "docs"
MANIFEST_PATH = DOCS_DIR / "manifest.json"
MAX_CHARS = 700
OVERLAP = 80
REQUIRED_FIELDS = {"doc_id", "title", "file", "visibility"}


def load_manifest() -> list[dict[str, str]]:
    """读取并校验 manifest.json 中的文档清单。"""
    if not MANIFEST_PATH.exists():
        raise FileNotFoundError(f"找不到文档清单：{MANIFEST_PATH}")

    data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    documents = data.get("documents")

    if not isinstance(documents, list) or not documents:
        raise ValueError("manifest.json 中缺少 documents 列表")

    seen_ids: set[str] = set()

    for entry in documents:
        missing_fields = REQUIRED_FIELDS - set(entry)
        if missing_fields:
            raise ValueError(f"清单项缺少字段：{sorted(missing_fields)}；内容={entry}")

        for field in REQUIRED_FIELDS:
            if not isinstance(entry[field], str) or not entry[field].strip():
                raise ValueError(f"清单项字段 {field} 必须是非空字符串；内容={entry}")

        if entry["doc_id"] in seen_ids:
            raise ValueError(f"doc_id 重复：{entry['doc_id']}")

        seen_ids.add(entry["doc_id"])

    return documents


def build_records(documents: list[dict[str, str]]) -> list[dict]:
    """读取文档、切块，并组装成待入库记录。"""
    records: list[dict] = []
    total_chars = 0

    print("=== 读取文档并切块 ===")

    for entry in documents:
        path = DOCS_DIR / entry["file"]

        if not path.exists():
            raise FileNotFoundError(f"找不到文档文件：{path}")

        text = path.read_text(encoding="utf-8")
        if not text.strip():
            raise ValueError(f"文档内容为空：{path}")

        chunks = chunk_markdown(
            text,
            max_chars=MAX_CHARS,
            overlap=OVERLAP,
        )

        if not chunks:
            raise ValueError(f"文档切块结果为空：{path}")

        total_chars += len(text)
        source = path.relative_to(ROOT).as_posix()

        for chunk_index, content in enumerate(chunks):
            records.append(
                {
                    "doc_id": entry["doc_id"],
                    "title": entry["title"],
                    "source": source,
                    "chunk_index": chunk_index,
                    "content": content,
                    "visibility": entry["visibility"],
                }
            )

        min_len = min(len(chunk) for chunk in chunks)
        max_len = max(len(chunk) for chunk in chunks)

        print(
            f"[{entry['doc_id']}] {entry['title']} | "
            f"visibility={entry['visibility']} | "
            f"chars={len(text)} | chunks={len(chunks)} | "
            f"chunk_len={min_len}..{max_len}"
        )

    print()
    print(f"文档数：{len(documents)}")
    print(f"总字符数：{total_chars}")
    print(f"总块数：{len(records)}")
    print()

    return records


def add_embeddings(records: list[dict]) -> None:
    """为每个 chunk 生成 embedding，并写回记录。"""
    print("=== 调用 embedding ===")

    texts = [record["content"] for record in records]
    vectors = embed_texts(texts)

    if len(vectors) != len(records):
        raise ValueError(
            f"向量数量不匹配：chunk {len(records)} 个，向量 {len(vectors)} 个"
        )

    for record, vector in zip(records, vectors):
        record["embedding"] = vector

    vector_dim = len(vectors[0]) if vectors else 0
    print(f"embedding 完成：{len(vectors)} 条，每条维度 {vector_dim}")
    print()


def save_records(
    records: list[dict],
    documents: list[dict[str, str]],
) -> None:
    """在单个事务中替换这些文档对应的 chunk。"""
    print("=== 写入 PostgreSQL ===")

    db = SessionLocal()

    try:
        doc_ids = [entry["doc_id"] for entry in documents]

        result = db.execute(
            delete(KnowledgeChunk).where(KnowledgeChunk.doc_id.in_(doc_ids))
        )
        print(f"删除旧 chunk：{result.rowcount} 条")

        db.add_all([KnowledgeChunk(**record) for record in records])
        db.commit()

        print(f"写入新 chunk：{len(records)} 条")

        total = db.scalar(select(func.count()).select_from(KnowledgeChunk))
        print(f"knowledge_chunks 当前总数：{total} 条")

    except Exception:
        db.rollback()
        print("入库失败，事务已回滚。")
        raise

    finally:
        db.close()

    print()


def main() -> None:
    documents = load_manifest()
    records = build_records(documents)
    add_embeddings(records)
    save_records(records, documents)

    print("文档入库完成。")


if __name__ == "__main__":
    main()