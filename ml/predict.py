import joblib
from pathlib import Path

# Locate the trained model
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "ticket_classifier.joblib"

# Load trained model
model = joblib.load(MODEL_PATH)


def predict_category(description):

    # Handle empty descriptions
    if not description or not description.strip():
        return {
            "category": "Other",
            "confidence": 0.0
        }

    # Predict ticket category
    prediction = model.predict([description])[0]

    # Calculate prediction confidence
    probabilities = model.predict_proba([description])[0]
    confidence = max(probabilities) * 100

    return {
        "category": prediction,
        "confidence": round(float(confidence), 2)
    }