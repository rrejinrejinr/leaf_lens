"""Pydantic models for request/response shapes (not database models)."""
from datetime import datetime

from pydantic import BaseModel


class PredictionItem(BaseModel):
    label: str
    crop: str
    disease: str
    confidence: float
    is_healthy: bool


class PredictResponse(BaseModel):
    id: int
    filename: str
    width: int
    height: int
    status: str                 # "confident" or "uncertain"
    reason: str | None = None   # why it is uncertain, if applicable
    blur_score: float
    top_predictions: list[PredictionItem]


class DocumentResponse(BaseModel):
    id: int
    title: str
    publisher: str | None
    source_url: str | None
    filename: str
    status: str                 # "processing" | "ready" | "failed"
    error_message: str | None
    page_count: int
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total_chunks: int

class ChatRequest(BaseModel):
    question: str
    crop: str | None = None
    top_k: int = 5


class ChatSource(BaseModel):
    document_id: int
    document_title: str
    page_number: int
    score: float
    excerpt: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource]


