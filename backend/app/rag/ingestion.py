"""Repeatable policy ingestion seam.

The demo catalog is deterministic and in-process. This module documents the production
adapter contract: load Markdown, chunk with overlap, create embeddings, upsert by
(document_id, chunk_id), and store vectors in pgvector with matching dimensions.
"""
from dataclasses import dataclass
from pathlib import Path
from backend.app.rag.policies import POLICIES

@dataclass(frozen=True)
class PolicyChunk:
    document_id: str
    chunk_id: str
    title: str
    filename: str
    category: str
    text: str

def load_policy_chunks(source_dir: str | None = None, chunk_size: int = 700, overlap: int = 100) -> list[PolicyChunk]:
    """Build stable chunks; replacing a document produces the same chunk IDs."""
    chunks: list[PolicyChunk] = []
    for policy in POLICIES:
        words = policy.content.split()
        step = max(1, chunk_size // 5 - overlap // 5)
        for index in range(0, len(words), step):
            text = " ".join(words[index:index + chunk_size // 5])
            if not text: continue
            chunks.append(PolicyChunk(policy.document_id, f"{policy.document_id}-{index // step + 1}", policy.title, policy.filename, policy.category, text))
            if index + chunk_size // 5 >= len(words): break
    return chunks
