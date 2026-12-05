
from ocr_engine import extract_text

image_path = "test.png"

print("\n===== SCREENSHOTSHIELD OCR TEST =====\n")

text = extract_text(image_path)

print("Extracted Text:")
print(text)

print("\n===== TEST COMPLETED =====")
