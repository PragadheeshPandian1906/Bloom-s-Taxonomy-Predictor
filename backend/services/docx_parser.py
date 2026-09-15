"""DOCX parser — extracts question cells and BL cells from all tables."""

import logging
from docx import Document
from docx.table import _Cell

logger = logging.getLogger(__name__)

# Column indices (0-based) in the question-paper tables
COL_QNUM     = 0
COL_QUESTION = 1
COL_MARKS    = 2
COL_CO       = 3
COL_BL       = 4

# Header text to skip
_SKIP_TEXTS = {"questions", "q.no", "marks", "co", "bl", "unit", "part"}


def _get_recursive_text(cell: _Cell) -> str:
    """Recursively extract all text from a cell, including nested tables."""
    texts = [p.text.strip() for p in cell.paragraphs if p.text.strip()]
    
    # Process nested tables
    for table in cell.tables:
        for row in table.rows:
            for nested_cell in row.cells:
                nested_text = _get_recursive_text(nested_cell)
                if nested_text:
                    texts.append(nested_text)
                    
    return " ".join(texts).strip()


def _is_header_or_empty(text: str) -> bool:
    """Return True if this cell should be skipped (header row or empty)."""
    stripped = text.strip()
    if not stripped:
        return True
    if stripped.lower() in _SKIP_TEXTS:
        return True
    return False


def _is_valid_question(text: str) -> bool:
    """Return True only for rows that contain actual question sentences."""
    stripped = text.strip()
    if _is_header_or_empty(stripped):
        return False
    # Must have at least 3 words to be a real question
    if len(stripped.split()) < 3:
        return False
    return True


def extract_question_cells(doc: Document) -> list[tuple[str, _Cell]]:
    """Walk all tables and return (question_text, bl_cell) pairs.

    Uses table.cell(r, c) for robust access to merged cells.
    """
    pairs: list[tuple[str, _Cell]] = []

    for table_idx, table in enumerate(doc.tables):
        # Determine if this table has the expected headers
        try:
            if len(table.rows) < 1: continue
            # Try to check if "questions" is in the second column of first row
            header_text = table.cell(0, COL_QUESTION).text.strip().lower()
            if "questions" not in header_text and "question" not in header_text:
                logger.debug("Table %d: No 'Questions' header found, skipping.", table_idx)
                continue
        except Exception as e:
            logger.debug("Table %d: Header check failed (%s), skipping.", table_idx, e)
            continue

        num_rows = len(table.rows)
        for r in range(1, num_rows):  # Start after header row
            try:
                # Use recursive extraction to catch text in nested tables
                question_text = _get_recursive_text(table.cell(r, COL_QUESTION))
                
                if not _is_valid_question(question_text):
                    continue

                # To avoid duplicate processing of the same merged question cell
                # we track if we've already added this specific cell object
                q_cell = table.cell(r, COL_QUESTION)
                
                # We need the physical cell for BL to write back
                bl_cell = table.cell(r, COL_BL)
                
                # Check if we already have this question cell (if it spanned multiple rows)
                if pairs and pairs[-1][1] == bl_cell:
                    # If the question text is exactly the same, it's just a merged row continuation
                    if pairs[-1][0] == question_text:
                        continue
                
                pairs.append((question_text, bl_cell))
                logger.info("Table %d, Row %d: Valid question found: %r", table_idx, r, question_text[:50])

            except Exception as e:
                logger.warning("Table %d, Row %d: Error accessing cells: %s", table_idx, r, e)

    logger.info("Total questions extracted for prediction: %d", len(pairs))
    return pairs
