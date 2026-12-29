"""Ties together PDF extraction, chunking, embedding, and storage.

This is the one place that knows the full ingestion sequence, so the API
route stays thin and the sequence is easy to test on its own.
"""
from sqlalchemy.orm import Session

from app.models import Chunk, Document
from app.services.chunker import chunk_pages
from app.services.embedder import embed_texts
from app.services.pdf_extractor import PdfExtractionError, extract_pages, has_extractable_text
from app.services.vector_store import add_vectors, remove_vectors


def ingest_document(db: Session, document: Document, pdf_bytes: bytes, crop: str | None = None) -> None:
    """Process a Document row that already exists with status 'processing'.

    On success: creates Chunk rows, adds their vectors to FAISS, and sets
    the Document's status to 'ready'. On failure: sets status to 'failed'
    with an error_message, and leaves no partial chunks or vectors behind.
    """
    try:
        pages = extract_pages(pdf_bytes)

        if not has_extractable_text(pages):
            document.status = "failed"
            document.error_message = (
                "No readable text was found in this PDF. Scanned image-only PDFs "
                "are not supported (OCR is out of scope for this project)."
            )
            document.page_count = len(pages)
            db.commit()
            return

        chunks = chunk_pages(pages)
        if not chunks:
            document.status = "failed"
            document.error_message = "No text chunks could be built from this PDF."
            document.page_count = len(pages)
            db.commit()
            return

        texts = [c.text for c in chunks]
        vectors = embed_texts(texts)

        chunk_rows = [
            Chunk(
                document_id=document.id,
                page_number=c.page_number,
                chunk_index=c.chunk_index,
                crop=crop,
                text=c.text,
            )
            for c in chunks
        ]
        db.add_all(chunk_rows)
        db.flush()  # assigns each chunk_rows[i].id without committing yet

        chunk_ids = [row.id for row in chunk_rows]
        add_vectors(chunk_ids, vectors)

        document.status = "ready"
        document.page_count = len(pages)
        document.error_message = None
        db.commit()

    except PdfExtractionError as exc:
        db.rollback()
        document.status = "failed"
        document.error_message = str(exc)
        db.commit()
    except Exception as exc:  # noqa: BLE001 - any other failure must still be recorded, not crash the request
        db.rollback()
        document.status = "failed"
        document.error_message = f"Unexpected error while processing the PDF: {exc}"
        db.commit()


def delete_document(db: Session, document: Document) -> None:
    """Delete a document, its chunks (via cascade), and their FAISS vectors."""
    chunk_ids = [c.id for c in document.chunks]
    remove_vectors(chunk_ids)
    db.delete(document)  # cascade="all, delete-orphan" on Document.chunks removes the Chunk rows
    db.commit()