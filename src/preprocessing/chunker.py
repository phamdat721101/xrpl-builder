"""
Document and code chunking utilities for XRPLBuilder.
"""

import re
from dataclasses import dataclass, field
from typing import Optional
import tiktoken


@dataclass
class Chunk:
    content: str
    chunk_index: int
    total_chunks: int
    token_count: int
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "content": self.content,
            "chunk_index": self.chunk_index,
            "total_chunks": self.total_chunks,
            "token_count": self.token_count,
            **self.metadata,
        }


class DocumentChunker:
    """Chunk documents (markdown, text) for RAG ingestion. 512 tokens default."""

    def __init__(self, max_tokens: int = 512, overlap_tokens: int = 50, model: str = "cl100k_base"):
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens
        self.encoding = tiktoken.get_encoding(model)

    def count_tokens(self, text: str) -> int:
        return len(self.encoding.encode(text))

    def chunk(self, text: str, metadata: Optional[dict] = None) -> list[Chunk]:
        if not text.strip():
            return []
        metadata = metadata or {}
        chunks = []
        sections = self._split_by_headers(text)
        current_chunk, current_tokens = "", 0

        for section in sections:
            section_tokens = self.count_tokens(section)
            if current_tokens + section_tokens <= self.max_tokens:
                current_chunk += section + "\n\n"
                current_tokens += section_tokens
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                if section_tokens > self.max_tokens:
                    chunks.extend(self._split_large_section(section))
                    current_chunk, current_tokens = "", 0
                else:
                    current_chunk = section + "\n\n"
                    current_tokens = section_tokens

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        final_chunks = self._apply_overlap(chunks)
        return [
            Chunk(content=c, chunk_index=i, total_chunks=len(final_chunks),
                  token_count=self.count_tokens(c), metadata=metadata.copy())
            for i, c in enumerate(final_chunks)
        ]

    def _split_by_headers(self, text: str) -> list[str]:
        sections = re.split(r"(?=^#{1,6}\s)", text, flags=re.MULTILINE)
        return [s.strip() for s in sections if s.strip()]

    def _split_large_section(self, section: str) -> list[str]:
        paragraphs = section.split("\n\n")
        chunks, current, tokens = [], "", 0
        for para in paragraphs:
            pt = self.count_tokens(para)
            if tokens + pt <= self.max_tokens:
                current += para + "\n\n"
                tokens += pt
            else:
                if current.strip():
                    chunks.append(current.strip())
                if pt > self.max_tokens:
                    chunks.extend(self._split_by_sentences(para))
                    current, tokens = "", 0
                else:
                    current, tokens = para + "\n\n", pt
        if current.strip():
            chunks.append(current.strip())
        return chunks

    def _split_by_sentences(self, text: str) -> list[str]:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        chunks, current, tokens = [], "", 0
        for s in sentences:
            st = self.count_tokens(s)
            if tokens + st <= self.max_tokens:
                current += s + " "
                tokens += st
            else:
                if current.strip():
                    chunks.append(current.strip())
                current, tokens = s + " ", st
        if current.strip():
            chunks.append(current.strip())
        return chunks

    def _apply_overlap(self, chunks: list[str]) -> list[str]:
        if len(chunks) <= 1 or self.overlap_tokens == 0:
            return chunks
        result = [chunks[0]]
        for i in range(1, len(chunks)):
            prev_tokens = self.encoding.encode(chunks[i - 1])
            overlap = self.encoding.decode(prev_tokens[-self.overlap_tokens:])
            result.append(f"...{overlap}\n\n{chunks[i]}")
        return result


class CodeChunker:
    """Chunk code files for RAG ingestion. 1024 tokens default."""

    SPLIT_PATTERNS = {
        ".rs": [
            r"(?=^(?:pub\s+)?fn\s+\w+)", r"(?=^(?:pub\s+)?struct\s+\w+)",
            r"(?=^(?:pub\s+)?enum\s+\w+)", r"(?=^(?:pub\s+)?impl\s+)",
            r"(?=^(?:pub\s+)?trait\s+\w+)", r"(?=^(?:pub\s+)?mod\s+\w+)",
        ],
        ".c": [
            r"(?=^\w[\w\s\*]+\w+\s*\([^)]*\)\s*\{)",  # C functions
            r"(?=^(?:typedef\s+)?struct\s+\w+)",
        ],
        ".h": [
            r"(?=^\w[\w\s\*]+\w+\s*\([^)]*\)\s*;)",  # C declarations
            r"(?=^#define\s+\w+)",
        ],
        ".ts": [
            r"(?=^(?:export\s+)?(?:async\s+)?function\s+\w+)",
            r"(?=^(?:export\s+)?class\s+\w+)",
            r"(?=^(?:export\s+)?interface\s+\w+)",
        ],
        ".js": [
            r"(?=^(?:export\s+)?(?:async\s+)?function\s+\w+)",
            r"(?=^(?:export\s+)?class\s+\w+)",
        ],
        ".sol": [
            r"(?=^contract\s+\w+)", r"(?=^\s*function\s+\w+)",
        ],
        ".py": [
            r"(?=^class\s+\w+)", r"(?=^def\s+\w+)", r"(?=^async\s+def\s+\w+)",
        ],
    }

    def __init__(self, max_tokens: int = 1024, overlap_lines: int = 5, model: str = "cl100k_base"):
        self.max_tokens = max_tokens
        self.overlap_lines = overlap_lines
        self.encoding = tiktoken.get_encoding(model)

    def count_tokens(self, text: str) -> int:
        return len(self.encoding.encode(text))

    def chunk(self, code: str, extension: str, metadata: Optional[dict] = None) -> list[Chunk]:
        if not code.strip():
            return []
        metadata = metadata or {}
        metadata["language"] = extension.lstrip(".")

        chunks = self._semantic_split(code, extension)
        if len(chunks) == 1 and self.count_tokens(chunks[0]) > self.max_tokens:
            chunks = self._line_split(code)

        final = []
        for c in chunks:
            if self.count_tokens(c) > self.max_tokens:
                final.extend(self._line_split(c))
            else:
                final.append(c)

        final = self._apply_line_overlap(final)
        return [
            Chunk(content=c, chunk_index=i, total_chunks=len(final),
                  token_count=self.count_tokens(c), metadata=metadata.copy())
            for i, c in enumerate(final)
        ]

    def _semantic_split(self, code: str, extension: str) -> list[str]:
        patterns = self.SPLIT_PATTERNS.get(extension, [])
        if not patterns:
            return [code]
        try:
            sections = re.split("|".join(patterns), code, flags=re.MULTILINE)
            return [s.strip() for s in sections if s.strip()]
        except re.error:
            return [code]

    def _line_split(self, code: str) -> list[str]:
        lines = code.splitlines()
        chunks, current, tokens = [], [], 0
        for line in lines:
            lt = self.count_tokens(line)
            if tokens + lt <= self.max_tokens:
                current.append(line)
                tokens += lt
            else:
                if current:
                    chunks.append("\n".join(current))
                current, tokens = [line], lt
        if current:
            chunks.append("\n".join(current))
        return chunks

    def _apply_line_overlap(self, chunks: list[str]) -> list[str]:
        if len(chunks) <= 1 or self.overlap_lines == 0:
            return chunks
        result = [chunks[0]]
        for i in range(1, len(chunks)):
            overlap = "\n".join(chunks[i - 1].splitlines()[-self.overlap_lines:])
            result.append(f"// ... continued from above\n{overlap}\n{chunks[i]}")
        return result
