"""Pydantic models for request/response shapes (not database models)."""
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