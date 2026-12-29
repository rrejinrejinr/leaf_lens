from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Chunk, Document
from app.schemas import DocumentListResponse, DocumentResponse
from app.services.ingestion import delete_document, ingest_document
from app.utils.errors import AppError

router = APIRouter(prefix="/knowledge", tags=["knowledge"])

MAX_PDF_MB = 20


@router.post("/documents", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    publisher: str | None = Form(None),
    source_url: str | None = Form(None),
    crop: str | None = Form(None),
    db: Session = Depends(get_db),
):
    """Upload a PDF, process it synchronously, and return its stored record.

    Processing happens in the request itself (not a background task) to
    keep this project simple; a large PDF will make the request take a
    few seconds, which the frontend's loading state covers.
    """
    if not (file.filename or "").lower().endswith(".pdf"):
        raise AppError("Only PDF files are accepted here.")

    data = await file.read(MAX_PDF_MB * 1024 * 1024 + 1)
    if len(data) == 0:
        raise AppError("The uploaded file is empty.")
    if len(data) > MAX_PDF_MB * 1024 * 1024:
        raise AppError(f"The file is too large. Maximum size is {MAX_PDF_MB} MB.")

    document = Document(
        title=title,
        publisher=publisher,
        source_url=source_url,
        filename=file.filename or "upload.pdf",
        status="processing",
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    ingest_document(db, document, data, crop=crop)
    db.refresh(document)

    return document


@router.get("/documents", response_model=DocumentListResponse)
def list_documents(db: Session = Depends(get_db)):
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    total_chunks = db.query(func.count(Chunk.id)).scalar() or 0
    return DocumentListResponse(documents=documents, total_chunks=total_chunks)


@router.delete("/documents/{document_id}")
def delete_document_route(document_id: int, db: Session = Depends(get_db)):
    document = db.get(Document, document_id)
    if document is None:
        raise AppError(f"No document with id {document_id} was found.")

    delete_document(db, document)
    return {"deleted": True, "id": document_id}