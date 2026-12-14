from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Prediction
from app.schemas import PredictResponse
from app.services.classifier import ModelNotLoadedError, load_model, predict as run_prediction
from app.services.image_preprocess import estimate_blur_score, prepare_tensor
from app.services.prediction_guard import evaluate_confidence, is_healthy_label
from app.utils.errors import AppError
from app.utils.validators import read_and_validate_image

router = APIRouter(tags=["predict"])

BLUR_WARNING_THRESHOLD = 100.0  # below this, the image is likely too blurry to trust


@router.post("/predict", response_model=PredictResponse)
async def predict_disease(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a leaf photo and get a disease prediction.

    Always validates the image first (same checks as before), then runs the
    real classifier. Low-confidence or ambiguous results are reported as
    "uncertain" rather than a guessed disease name.
    """
    image = await read_and_validate_image(file)

    try:
        load_model()  # safe to call again; does nothing if already loaded (loaded at app startup)
    except ModelNotLoadedError as exc:
        raise AppError(str(exc)) from exc

    blur_score = estimate_blur_score(image.data)
    tensor = prepare_tensor(image.data)
    top_predictions = run_prediction(tensor)

    guard = evaluate_confidence(top_predictions)
    reason = guard.reason
    if blur_score < BLUR_WARNING_THRESHOLD and guard.status == "confident":
        reason = (
            f"The image looks blurry (sharpness score {blur_score:.0f}), "
            "which can reduce prediction reliability."
        )

    predictions_out = [
        {
            **p,
            "is_healthy": is_healthy_label(p["crop"], p["disease"]),
        }
        for p in top_predictions
    ]

    row = Prediction(
        filename=file.filename or "upload",
        image_width=image.width,
        image_height=image.height,
        status=guard.status,
        top_predictions=top_predictions,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    return PredictResponse(
        id=row.id,
        filename=row.filename,
        width=row.image_width,
        height=row.image_height,
        status=row.status,
        reason=reason,
        blur_score=round(blur_score, 1),
        top_predictions=predictions_out,
    )