
import joblib
from pathlib import Path

MODEL_PATH = Path(__file__).parent / "model.pkl"

model = joblib.load(MODEL_PATH)

def classify_document(text):

    if not text or not text.strip():
        return {
            "category": "Other",
            "confidence": 0,
            "reason": "No readable text found"
        }

    probabilities = model.predict_proba([text])[0]

    classes = model.classes_

    best_index = probabilities.argmax()

    category = classes[best_index]
    confidence = round(probabilities[best_index] * 100, 2)

    return {
        "category": category,
        "confidence": confidence,
        "reason": "Classified using local TF-IDF ML model"
    }
