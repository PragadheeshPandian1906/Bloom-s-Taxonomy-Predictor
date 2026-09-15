"""
Bloom's Taxonomy BL Prediction — FastAPI Backend
=================================================

Endpoint:
    POST /analyze-question-paper
        Accepts a .docx file, fills in the BL column with predicted
        Bloom's Taxonomy levels (L1–L6), and returns the updated file.
"""

import logging
import os
import sys
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

# ── Make sibling packages importable when running from the backend/ dir ───────
sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils.file_handler import validate_docx, save_upload, unique_filename, RESPONSE_CONTENT_TYPE  # noqa: E402
from services.taxonomy_predictor import process_document  # noqa: E402
from model.bloom_model import predict_batch  # noqa: E402

class BatchRequest(BaseModel):
    questions: list[str]

# ── Logging setup ─────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── FastAPI app ────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Bloom's Taxonomy BL Predictor",
    description=(
        "Upload an Anna University question-paper (.docx). "
        "The backend fills in the BL column with Bloom's Taxonomy levels "
        "(L1–L6) and returns the updated document."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Directory setup ────────────────────────────────────────────────────────────
_BASE    = Path(__file__).resolve().parent
UPLOADS  = _BASE / "uploads"
OUTPUTS  = _BASE / "outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.get("/", tags=["health"])
async def root():
    """Health-check endpoint."""
    return {"status": "ok", "message": "BL Prediction API is running."}


@app.post("/analyze-question-paper", tags=["prediction"])
async def analyze_question_paper(file: UploadFile = File(...)):
    """Analyze a question paper and fill in Bloom's Taxonomy levels.
    Returns JSON results and a file_id for later download.
    """
    validate_docx(file)
    logger.info("Received file: %s", file.filename)

    upload_path = UPLOADS / unique_filename(prefix="upload_")
    try:
        await save_upload(file, upload_path)
    except Exception as exc:
        logger.error("Failed to save upload: %s", exc)
        raise HTTPException(status_code=500, detail="Could not save uploaded file.")

    output_filename = unique_filename(prefix="processed_")
    output_path = OUTPUTS / output_filename
    
    try:
        results = process_document(upload_path, output_path)
    except Exception as exc:
        logger.error("Processing failed: %s", exc, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Document processing error: {exc}")
    finally:
        upload_path.unlink(missing_ok=True)

    return {
        "file_id": output_filename,
        "results": results,
        "filename": f"{Path(file.filename).stem}_BL_predicted.docx"
    }


@app.post("/predict-batch", tags=["prediction"])
async def predict_manual_batch(request: BatchRequest):
    """Predict Bloom's Taxonomy levels for a list of strings."""
    if not request.questions:
        return {"results": []}
    
    predictions = predict_batch(request.questions)
    results = [
        {"question": q, "label": p} 
        for q, p in zip(request.questions, predictions)
    ]
    return {"results": results}


@app.get("/download/{file_id}", tags=["prediction"])
async def download_file(file_id: str):
    """Download a previously processed file."""
    file_path = OUTPUTS / file_id
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found or expired.")
    
    return FileResponse(
        path=str(file_path),
        media_type=RESPONSE_CONTENT_TYPE,
        filename=f"processed_{file_id}"
    )
