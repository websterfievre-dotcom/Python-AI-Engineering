"""Load domain documents and cache each LangChain vector store independently."""
import hashlib
import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore

from .config import ROOT
from .schemas import DOMAINS

MIN_CHUNKS = 50


def read_domain(department: str) -> list[Document]:
    if department not in DOMAINS:
        raise ValueError("Departamento inválido.")
    directory = ROOT / "data" / f"{department}_docs"
    docs = []
    for path in sorted(directory.glob("*.md")):
        raw = path.read_text(encoding="utf-8-sig")
        for match in re.finditer(r"(?ms)^## ([^\n]+)\n(.+?)(?=^## |\Z)", raw):
            title, text = match.group(1).strip(), match.group(2).strip()
            if not text:
                continue
            cid = f"{department}-{len(docs) + 1:03}"
            docs.append(Document(id=cid, page_content=f"{title}\n{text}",
                                 metadata={"chunk_id": cid, "title": title, "department": department,
                                           "source": path.relative_to(ROOT).as_posix()}))
    if len({doc.page_content for doc in docs}) < MIN_CHUNKS:
        raise ValueError(f"{department} precisa de 50 trechos diferentes.")
    return docs


def _fingerprint(docs: list[Document], embedding_id: str) -> str:
    text = json.dumps([embedding_id, [d.model_dump() for d in docs]], sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()


def store_for(department: str, embedding: Embeddings, embedding_id: str, *, cache: bool = True):
    docs = read_domain(department)
    if not cache:
        return InMemoryVectorStore.from_documents(docs, embedding)
    directory = ROOT / ".cache" / "stores"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{department}-{_fingerprint(docs, embedding_id)}.json"
    if path.is_file():
        return InMemoryVectorStore.load(str(path), embedding=embedding)
    store = InMemoryVectorStore.from_documents(docs, embedding)
    with NamedTemporaryFile(dir=directory, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        store.dump(str(temporary))
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return store
