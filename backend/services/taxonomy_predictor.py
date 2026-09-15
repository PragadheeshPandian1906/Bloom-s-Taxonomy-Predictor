"""Taxonomy predictor — orchestrates DOCX parsing, ML prediction, and writing."""

import logging
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from services.docx_parser import extract_question_cells
from model.bloom_model import predict_batch

logger = logging.getLogger(__name__)


def _set_cell_text(cell, text: str) -> None:
    """Clear a cell and set its text, preserving the paragraph structure."""
    # Clear existing paragraphs
    for para in cell.paragraphs:
        for run in para.runs:
            run.text = ""
        # Set the text on the first run or create one
        if para.runs:
            para.runs[0].text = text
        else:
            para.add_run(text)
        # Only fill the first paragraph, clear any extras
        text = ""  # subsequent paragraphs get emptied


def process_document(input_path: str | Path, output_path: str | Path) -> list[dict[str, str]]:
    """Process a question paper DOCX: predict BL levels and write them back.

    Args:
        input_path:  Path to the uploaded `.docx` file.
        output_path: Path where the modified `.docx` will be saved.

    Returns:
        List of dicts: [{"question": "...", "label": "L1"}, ...]
    """
    input_path  = Path(input_path)
    output_path = Path(output_path)

    logger.info("Opening document: %s", input_path)
    doc = Document(str(input_path))

    # Step 1 — extract (question_text, bl_cell) pairs
    pairs = extract_question_cells(doc)

    if not pairs:
        logger.warning("No valid questions found in the document.")
        doc.save(str(output_path))
        return []

    # Step 2 — batch-predict all questions at once
    questions  = [q for q, _ in pairs]
    bl_cells   = [cell for _, cell in pairs]

    logger.info("Running batch prediction on %d questions ...", len(questions))
    predictions = predict_batch(questions)

    # Step 3 — write predictions back into BL cells and prepare results for UI
    results = []
    for q, cell, pred in zip(questions, bl_cells, predictions):
        _set_cell_text(cell, pred)
        results.append({"question": q, "label": pred})
        logger.info("  [%s] %s", pred, q[:80])

    # Step 4 — save modified document
    doc.save(str(output_path))
    logger.info("Saved processed document to: %s", output_path)

    return results
