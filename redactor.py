
from PIL import Image, ImageDraw
import pytesseract
from pytesseract import Output
import re


pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def normalize_text(text):
    """Normalize text for OCR matching."""
    return re.sub(r"[^a-z0-9]", "", str(text).lower())


def find_all_occurrences(text, pattern):
    """Find every occurrence of a pattern, including repeated values."""

    if not pattern:
        return []

    positions = []
    start = 0

    while True:
        index = text.find(pattern, start)

        if index == -1:
            break

        positions.append(index)

        # Move forward by one to also detect overlapping matches.
        start = index + 1

    return positions


def redact_image(
    image_path,
    detections,
    output_path,
    selected_indices=None
):
    """
    Redact sensitive information detected through OCR.

    selected_indices:
        None = redact all detections.
        List of indices = redact only selected detections.

    Every OCR occurrence of a selected value is redacted.
    """

    image = Image.open(image_path).convert("RGB")

    # =====================================
    # VALIDATE SELECTED DETECTIONS
    # =====================================

    if selected_indices is not None:

        if not isinstance(selected_indices, list):
            raise ValueError("Selected indices must be a list.")

        if not all(
            isinstance(index, int) and not isinstance(index, bool)
            for index in selected_indices
        ):
            raise ValueError("Invalid detection selection.")

        if len(selected_indices) != len(set(selected_indices)):
            raise ValueError("Duplicate detection indices are not allowed.")

        if any(
            index < 0 or index >= len(detections)
            for index in selected_indices
        ):
            raise ValueError("Detection index is out of range.")

        detections = [
            detections[index]
            for index in selected_indices
        ]

    if not detections:
        raise ValueError("No sensitive information was selected.")

    # =====================================
    # EXTRACT OCR WORD POSITIONS
    # =====================================

    ocr_data = pytesseract.image_to_data(
        image,
        output_type=Output.DICT
    )

    words = []
    combined_text = ""
    character_map = []

    print("\n===== SCREENSHOTSHIELD REDACTION =====")

    for i, word in enumerate(ocr_data["text"]):

        word = word.strip()

        if not word:
            continue

        normalized_word = normalize_text(word)

        if not normalized_word:
            continue

        word_index = len(words)

        words.append({
            "left": ocr_data["left"][i],
            "top": ocr_data["top"][i],
            "width": ocr_data["width"][i],
            "height": ocr_data["height"][i],
            "block_num": ocr_data["block_num"][i],
            "par_num": ocr_data["par_num"][i],
            "line_num": ocr_data["line_num"][i]
        })

        # Join normalized words for matching values
        # split across multiple OCR words.
        combined_text += normalized_word

        # Map every normalized character to its OCR word.
        character_map.extend(
            [word_index] * len(normalized_word)
        )

    draw = ImageDraw.Draw(image)

    # =====================================
    # REDACT SELECTED SENSITIVE VALUES
    # =====================================

    total_rectangles = 0

    for detection in detections:

        original_value = detection["value"]

        sensitive_value = normalize_text(original_value)

        print(
            "\nChecking:",
            detection["type"],
            original_value
        )

        if not sensitive_value:
            print("Skipped: Empty normalized value.")
            continue

        occurrences = find_all_occurrences(
            combined_text,
            sensitive_value
        )

        if not occurrences:
            print("WARNING: Value not found in OCR positions.")
            continue

        print("Occurrences found:", len(occurrences))

        for occurrence in occurrences:

            start = occurrence
            end = start + len(sensitive_value)

            matched_indices = sorted(set(
                character_map[start:end]
            ))

            if not matched_indices:
                continue

            # Group matched words by OCR line.
            # This prevents one large rectangle from covering
            # unrelated content across multiple lines.

            line_groups = {}

            for word_index in matched_indices:

                word_info = words[word_index]

                line_key = (
                    word_info["block_num"],
                    word_info["par_num"],
                    word_info["line_num"]
                )

                if line_key not in line_groups:
                    line_groups[line_key] = []

                line_groups[line_key].append(word_info)

            # Draw one rectangle for each matched OCR line.
            for line_words in line_groups.values():

                left = min(
                    word["left"] for word in line_words
                )

                top = min(
                    word["top"] for word in line_words
                )

                right = max(
                    word["left"] + word["width"]
                    for word in line_words
                )

                bottom = max(
                    word["top"] + word["height"]
                    for word in line_words
                )

                margin = 6

                draw.rectangle(
                    [
                        max(0, left - margin),
                        max(0, top - margin),
                        min(image.width, right + margin),
                        min(image.height, bottom + margin)
                    ],
                    fill="black"
                )

                total_rectangles += 1

        print(
            "Processed:",
            detection["type"]
        )

    # =====================================
    # SAVE PROTECTED IMAGE
    # =====================================

    image.save(output_path)

    print("\nTotal redaction rectangles:", total_rectangles)

    print("Protected image saved:", output_path)

    print("===== REDACTION COMPLETED =====\n")

    return output_path
