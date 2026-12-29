"""Retrieval-augmented generation over the knowledge base, using Groq."""
from dataclasses import dataclass

from groq import Groq
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Chunk, Document
from app.services.embedder import embed_query
from app.services.vector_store import search as search_vectors
from app.utils.errors import AppError

TOP_K_DEFAULT = 5
MAX_CONTEXT_CHARS = 6000  # keeps the prompt small and fast on Groq
MIN_SIMILARITY = 0.3  # chunks scoring below this are treated as irrelevant noise

SYSTEM_PROMPT = (
    "You are an agricultural assistant helping a farmer or student understand "
    "crop diseases. Answer the question using ONLY the context passages given "
    "below. Do not mention the passages, sources, or numbering in your answer — "
    "just give the information directly as if it were your own knowledge. If the "
    "context does not contain enough information to answer, say so plainly "
    "instead of guessing. Keep the answer concise and practical."
)

@dataclass
class RetrievedChunk:
    chunk_id: int
    document_id: int
    document_title: str
    page_number: int
    score: float
    text: str


def _get_groq_client() -> Groq:
    if not settings.GROQ_API_KEY:
        raise AppError(
            "GROQ_API_KEY is not set. Add a real key to backend/.env to enable the chat assistant."
        )
    return Groq(api_key=settings.GROQ_API_KEY)


def retrieve_chunks(
    db: Session, question: str, crop: str | None = None, top_k: int = TOP_K_DEFAULT
) -> list[RetrievedChunk]:
    """Embed the question, search FAISS, then load the matching chunk text from SQL."""
    query_vector = embed_query(question)
    # Over-fetch when filtering by crop, since some results will get dropped.
    raw_results = search_vectors(query_vector, top_k=top_k * 4 if crop else top_k)
    print(f"DEBUG scores for '{question}': {raw_results}")
    if not raw_results:
        return []

    relevant_results = [(cid, score) for cid, score in raw_results if score >= MIN_SIMILARITY]
    ids_in_order = [chunk_id for chunk_id, _ in relevant_results]
    scores_by_id = {chunk_id: score for chunk_id, score in relevant_results}

    if not ids_in_order:
        return []

    rows = (
        db.query(Chunk, Document)
        .join(Document, Chunk.document_id == Document.id)
        .filter(Chunk.id.in_(ids_in_order))
        .all()
    )
    by_id = {chunk.id: (chunk, document) for chunk, document in rows}

    results: list[RetrievedChunk] = []
    for chunk_id in ids_in_order:
        pair = by_id.get(chunk_id)
        if pair is None:
            continue  # stale FAISS id with no matching row; skip rather than fail
        chunk, document = pair
        if crop and chunk.crop and chunk.crop != crop:
            continue
        results.append(
            RetrievedChunk(
                chunk_id=chunk.id,
                document_id=document.id,
                document_title=document.title,
                page_number=chunk.page_number,
                score=scores_by_id[chunk_id],
                text=chunk.text,
            )
        )
        if len(results) >= top_k:
            break

    return results


def _build_context(chunks: list[RetrievedChunk]) -> str:
    parts: list[str] = []
    used_chars = 0
    for i, chunk in enumerate(chunks, start=1):
        block = f'[{i}] (from "{chunk.document_title}", page {chunk.page_number})\n{chunk.text}\n'
        if used_chars + len(block) > MAX_CONTEXT_CHARS and parts:
            break
        parts.append(block)
        used_chars += len(block)
    return "\n".join(parts)


def answer_question(
    db: Session, question: str, crop: str | None = None, top_k: int = TOP_K_DEFAULT
) -> dict:
    """Retrieve relevant chunks and ask Groq to answer using them.

    Returns {"answer": str, "sources": list[RetrievedChunk]}.
    """
    chunks = retrieve_chunks(db, question, crop=crop, top_k=top_k)
    if not chunks:
        return {
            "answer": (
                "I couldn't find anything relevant in the knowledge base yet. "
                "Try uploading a document about this topic, or rephrase the question."
            ),
            "sources": [],
        }

    context = _build_context(chunks)
    client = _get_groq_client()

    completion = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
        ],
        temperature=0.2,
        max_tokens=600,
    )
    answer = completion.choices[0].message.content or ""

    return {"answer": answer.strip(), "sources": chunks}
