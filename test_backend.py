import requests
import os
from pathlib import Path

# Paths
BASE_DIR = Path(r"c:\Users\Pragadheesh Pandian\Desktop\BL-Prediction")
SAMPLE_FILE = BASE_DIR / "UG _ QP Format.docx"
OUTPUT_FILE = BASE_DIR / "processed_UG_QP_Format.docx"
API_URL = "http://127.0.0.1:8000/analyze-question-paper"

def test_analyze_endpoint():
    print(f"Testing API at {API_URL}...")
    
    if not SAMPLE_FILE.exists():
        print(f"Error: Sample file not found at {SAMPLE_FILE}")
        return

    with open(SAMPLE_FILE, "rb") as f:
        files = {"file": (SAMPLE_FILE.name, f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        response = requests.post(API_URL, files=files)

    if response.status_code == 200:
        with open(OUTPUT_FILE, "wb") as f:
            f.write(response.content)
        print(f"Success! Processed file saved to {OUTPUT_FILE}")
        print("Please open the file to verify the BL column is filled with L1-L6.")
    else:
        print(f"Failed! Status Code: {response.status_code}")
        print(f"Response: {response.text}")

if __name__ == "__main__":
    test_analyze_endpoint()
