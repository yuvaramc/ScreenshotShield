from redactor import redact_image

test_detections = [
    {"type": "Email Address", "value": "ananya.sharma@gmail.com"},
    {"type": "Phone Number", "value": "9123456780"}
]

redact_image(
    "test.png",
    test_detections,
    "protected_test.png"
)

print("Redaction test completed!")
print("Check protected_test.png")