
import pytesseract
from PIL import Image

# Connect Python to the Tesseract OCR engine
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text(image_path):
    """
    Extract visible text from an image using Tesseract OCR.
    """

    try:
        image = Image.open(image_path)

        # Convert image to RGB
        image = image.convert("RGB")

        # Extract text
        extracted_text = pytesseract.image_to_string(
            image,
            lang="eng"
        )

        return extracted_text.strip()

    except Exception as error:
        print("OCR Error:", error)
        return ""
