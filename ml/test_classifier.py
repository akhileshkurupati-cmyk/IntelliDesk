import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "ticket_classifier.joblib"

# Load trained model
model = joblib.load(MODEL_PATH)

# New tickets for testing
tickets = [
    "My laptop keyboard stopped working",
    "Office internet is extremely slow",
    "I forgot my company account password",
    "Microsoft application keeps crashing",
    "VPN disconnects whenever I connect"
]

print("\nINTELLIDESK AI TICKET CLASSIFICATION\n")

for ticket in tickets:

    prediction = model.predict([ticket])[0]

    probabilities = model.predict_proba([ticket])[0]
    confidence = max(probabilities) * 100

    print("Ticket:", ticket)
    print("Predicted Category:", prediction)
    print("Confidence:", round(confidence, 2), "%")
    print("-" * 50)