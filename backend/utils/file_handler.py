"""File handling utilities — validation and temporary file management."""

import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile


ALLOWED_CONTENT_TYPES = {
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/octet-stream",  # some clients send this for .docx
}

RESPONSE_CONTENT_TYPE = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)


def validate_docx(file: UploadFile) -> None:
    """Raise HTTPException 400 if the uploaded file is not a .docx."""
    filename = file.filename or ""
    if not filename.lower().endswith(".docx"):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Expected a .docx file, got: '{filename}'",
        )


def unique_filename(prefix: str = "", suffix: str = ".docx") -> str:
    """Generate a unique filename using UUID4."""
    return f"{prefix}{uuid.uuid4().hex}{suffix}"


async def save_upload(file: UploadFile, dest: Path) -> None:
    """Read the uploaded file bytes and write them to *dest*."""
    contents = await file.read()
    dest.write_bytes(contents)
