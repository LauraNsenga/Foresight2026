"""
image.py — Router for image upload and analysis endpoints.

💡 LEARNING NOTE — What is a Router?
A FastAPI Router is like a mini-app. It groups related endpoints together.
We register it in main.py with a prefix (/api/image), so all endpoints
here automatically live under that path.

💡 LEARNING NOTE — What is a Pydantic model?
FastAPI uses Pydantic for request/response validation. When you define a
response model, FastAPI automatically:
  - Validates the response shape before sending it
  - Generates OpenAPI docs for that endpoint
  - Gives you nice type hints throughout your code
"""

from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from pydantic import BaseModel
from typing import Optional
from services.model_service import classify_image
from services.llm_service import explain_image_result

router = APIRouter()


# 💡 LEARNING NOTE — Response models (Pydantic BaseModel)
# This defines the exact shape of data we send back to the frontend.
# FastAPI enforces this — if our code returns something different, it errors.
class ImageAnalysisResponse(BaseModel):
    cancer_type: str
    interpreted_label: str
    confidence: float
    is_high_confidence: bool
    explanation: str          # Claude's plain-language explanation
    disclaimer: str


@router.post("/analyze", response_model=ImageAnalysisResponse)
async def analyze_image(
    # 💡 LEARNING NOTE — UploadFile vs bytes
    # UploadFile is FastAPI's abstraction for multipart file uploads.
    # It streams the file, so large files don't blow up your server's memory.
    file: UploadFile = File(...),
    cancer_type: str = Form(...)  # "breast", "cervical", or "uterine"
):
    """
    Upload a medical image and get a cancer risk assessment + Claude explanation.

    - **file**: Medical image (JPG, PNG, TIFF)
    - **cancer_type**: Which cancer type to assess ("breast", "cervical", "uterine")
    """

    # Validate cancer type
    valid_types = ["breast", "cervical", "uterine"]
    if cancer_type not in valid_types:
        # 💡 HTTPException sends a proper HTTP error response (not a crash)
        raise HTTPException(
            status_code=400,
            detail=f"cancer_type must be one of: {valid_types}"
        )

    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/tiff", "image/jpg"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"File must be an image (JPG, PNG, or TIFF). Got: {file.content_type}"
        )

    # Read the file bytes
    # 💡 await is needed because reading from disk is I/O — async lets other
    # requests run while we wait for the file read to complete
    image_bytes = await file.read()

    # Cap file size at 10MB
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image must be under 10MB")

    # Run the pretrained model
    model_result = classify_image(image_bytes, cancer_type)

    # Get Claude's explanation
    # 💡 LEARNING NOTE — We pass the model result TO the LLM.
    # This is a common pattern: ML model does the classification,
    # LLM adds the natural language layer. Two models, one pipeline.
    explanation = await explain_image_result(
        cancer_type=cancer_type,
        model_label=model_result["interpreted_label"],
        confidence=model_result["confidence"],
        image_filename=file.filename or "uploaded_image"
    )

    return ImageAnalysisResponse(
        cancer_type=cancer_type,
        interpreted_label=model_result["interpreted_label"],
        confidence=model_result["confidence"],
        is_high_confidence=model_result["is_high_confidence"],
        explanation=explanation,
        disclaimer="This tool is for informational purposes only and does not constitute medical advice."
    )
