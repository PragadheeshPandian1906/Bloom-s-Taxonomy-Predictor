"""
One-time script to regenerate and save the TF-IDF vectorizer from B.csv.
Run this ONCE before starting the FastAPI server.

Usage:
    python generate_vectorizer.py
"""

import re
import pickle
import nltk
import pandas as pd
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer

# Download stopwords if not already present
nltk.download("stopwords", quiet=True)
stop_words = set(stopwords.words("english"))


def clean_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"\d+", " ", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    words = text.split()
    words = [w for w in words if w not in stop_words and len(w) > 2]
    return " ".join(words)


if __name__ == "__main__":
    print("Loading dataset B.csv ...")
    df = pd.read_csv("B.csv", sep="\t", encoding="ISO-8859-1")
    print(f"  Loaded {len(df)} rows. Columns: {list(df.columns)}")

    print("Cleaning questions ...")
    df["Clean_Question"] = df["Question"].apply(clean_text)

    print("Fitting TF-IDF vectorizer (max_features=5000, ngram_range=(1,2)) ...")
    vectorizer = TfidfVectorizer(max_features=5000, ngram_range=(1, 2))
    vectorizer.fit(df["Clean_Question"])

    output_path = "vectorizer.pkl"
    with open(output_path, "wb") as f:
        pickle.dump(vectorizer, f)

    print(f"Vectorizer saved to: {output_path}")
    print("Done! You can now start the FastAPI server.")
