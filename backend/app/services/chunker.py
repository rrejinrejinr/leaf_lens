"""Split extracted page text into overlapping chunks for embedding.

Each chunk remembers which page it came from, so later we can cite
"document X, page Y" rather than just a blob of text.
"""
import re
from dataclasses import dataclass

CHUNK_SIZE = 800       # target characters per chunk
CHUNK_OVERLAP = 150    # characters shared between consecutive chunks, so an
                       # idea that spans a chunk boundary is not lost


@dataclass
class Chunk:
    chunk_index: int
    page_number: int
    text: str


def _split_into_sentences(text: str) -> list[str]:
    """A simple sentence splitter: good enough for fact-sheet style text
    without pulling in a full NLP library just for this.
    """
    # Split after '.', '!', or '?' followed by whitespace, keeping it simple.
    pieces = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in pieces if p]


def chunk_pages(pages: list[dict]) -> list[Chunk]:
    """Turn [{"page_number": 1, "text": "..."}, ...] into a flat list of
    Chunk objects, built by grouping sentences up to CHUNK_SIZE characters,
    with CHUNK_OVERLAP characters carried into the next chunk.
    """
    chunks: list[Chunk] = []
    index = 0

    for page in pages:
        sentences = _split_into_sentences(page["text"])
        if not sentences:
            continue

        current = ""
        for sentence in sentences:
            candidate = f"{current} {sentence}".strip() if current else sentence

            if len(candidate) > CHUNK_SIZE and current:
                chunks.append(Chunk(chunk_index=index, page_number=page["page_number"], text=current))
                index += 1
                # Carry the tail of the current chunk forward for overlap.
                current = current[-CHUNK_OVERLAP:] + " " + sentence
            else:
                current = candidate

        if current.strip():
            chunks.append(Chunk(chunk_index=index, page_number=page["page_number"], text=current.strip()))
            index += 1

    return chunks