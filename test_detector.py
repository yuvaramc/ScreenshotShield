
from detector import detect_sensitive_info

test_text = """
Email Address: ananya.sharma@gmail.com
Mobile Number: 9123456780
UPI ID: ananya@okaxis
Transaction ID: TXN2026120456789
Account Number: 123456789012
PAN Number: ABCDE1234F
"""

print("\n===== SCREENSHOTSHIELD ML + RULE DETECTOR TEST =====")

results = detect_sensitive_info(test_text)

print("\nTotal detections:", len(results))

for item in results:
    print("\nType:", item["type"])
    print("Value:", item["value"])
    print("Risk Level:", item["risk"])
    print("ML Prediction:", item["ml_prediction"])
    print("ML Confidence:", item["ml_confidence"])

print("\n===== TEST COMPLETED =====")
