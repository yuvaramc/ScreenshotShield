
import pickle

# Load trained ML model
with open("screenshotshield_model.pkl", "rb") as file:
    model = pickle.load(file)


# New text examples for prediction
test_messages = [
    "Please contact me at demo@gmail.com",
    "My mobile number is 9876543210",
    "PAN details: ABCDE1234F",
    "Aadhaar number: 1234 5678 9012",
    "Send payment to user@okaxis",
    "Transaction ID: TXN987654321",
    "Bank account number: 123456789012",
    "Welcome to ScreenshotShield"
]


print("\n===== SCREENSHOTSHIELD ML PREDICTION TEST =====\n")


for message in test_messages:

    prediction = model.predict([message])[0]

    probabilities = model.predict_proba([message])[0]

    confidence = max(probabilities) * 100

    print("Input:", message)
    print("Predicted Category:", prediction)
    print("Model Confidence:", round(confidence, 2), "%")
    print("-" * 55)


print("\n===== PREDICTION TEST COMPLETED =====")
