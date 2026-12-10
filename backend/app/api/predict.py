from fastapi import APIRouter, File, UploadFile

from app.utils.validators import read_and_validate_image

router = APIRouter(tags=["images"])


@router.post("/validate-image")
async def validate_image(file: UploadFile = File(...)):
    """Temporary endpoint to test upload validation (replaced by /predict in Batch 3)."""
    image = await read_and_validate_image(file)
    return {
        "filename": file.filename,
        "format": image.format,
        "width": image.width,
        "height": image.height,
        "size_kb": round(len(image.data) / 1024, 1),
    }