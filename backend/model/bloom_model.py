"""Bloom's Taxonomy ML model loader and predictor."""

import os
import re
import pickle
import logging
import nltk
from pathlib import Path

nltk.download("stopwords", quiet=True)
from nltk.corpus import stopwords  # noqa: E402

logger = logging.getLogger(__name__)

# Paths relative to this file's parent (backend/) then one level up to project root
_HERE = Path(__file__).resolve().parent          # backend/model/
_ROOT = _HERE.parent.parent                       # BL-Prediction/

MODEL_PATH      = _ROOT / "model.pkl"
ENCODER_PATH    = _ROOT / "label_encoder.pkl"
VECTORIZER_PATH = _ROOT / "vectorizer.pkl"

# ── label mapping: BT1→L1 … BT6→L6 ─────────────────────────────────────────
_BT_TO_L = {f"BT{i}": f"L{i}" for i in range(1, 7)}

# ── load artifacts once at import time ───────────────────────────────────────
def _load(path: Path, name: str):
    if not path.exists():
        raise FileNotFoundError(
            f"{name} not found at {path}. "
            "Run generate_vectorizer.py first if it is the vectorizer."
        )
    with open(path, "rb") as fh:
        return pickle.load(fh)


_model      = _load(MODEL_PATH,      "model.pkl")
_label_enc  = _load(ENCODER_PATH,   "label_encoder.pkl")
_vectorizer = _load(VECTORIZER_PATH, "vectorizer.pkl")

_stop_words = set(stopwords.words("english"))

logger.info("Bloom model, label encoder, and vectorizer loaded successfully.")


# ── preprocessing ─────────────────────────────────────────────────────────────
def clean_text(text: str) -> str:
    """Identical preprocessing used during training (notebook)."""
    text = str(text).lower()
    text = re.sub(r"\d+", " ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    words = [w for w in text.split() if w not in _stop_words and len(w) > 2]
    return " ".join(words)


# ── prediction ────────────────────────────────────────────────────────────────
def predict_bloom_level(question: str) -> str:
    """Predict the Bloom's Taxonomy level for a single question.

    Returns a string like "L1", "L2", ..., "L6".
    """
    cleaned = clean_text(question)
    vec = _vectorizer.transform([cleaned])
    encoded = _model.predict(vec)[0]
    bt_label = _label_enc.inverse_transform([encoded])[0]  # e.g. "BT2"
    return _BT_TO_L.get(bt_label, bt_label)


def predict_batch(questions: list[str]) -> list[str]:
    """Batch-predict Bloom's Taxonomy levels.

    Args:
        questions: List of raw question strings.

    Returns:
        List of predicted level strings ("L1"–"L6"), same order as input.
    """
    if not questions:
        return []
    cleaned = [clean_text(q) for q in questions]
    vecs = _vectorizer.transform(cleaned)
    encoded_list = _model.predict(vecs)
    bt_labels = _label_enc.inverse_transform(encoded_list)
    return [_BT_TO_L.get(bt, bt) for bt in bt_labels]
