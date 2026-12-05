
from ocr_engine import extract_text
from detector import detect_sensitive_info


def normalize_value(value):
    """Normalize detected values for comparison."""
    return "".join(
        character.lower()
        for character in str(value)
        if character.isalnum()
    )


def verify_redaction(image_path, selected_detections=None):
    """
    Verify whether the information selected for redaction
    is still detectable in the protected screenshot.
    """

    if selected_detections is None:
        selected_detections = []

    extracted_text = extract_text(image_path)
    remaining_detections = detect_sensitive_info(extracted_text)

    selected_remaining = []

    for selected in selected_detections:
        selected_value = normalize_value(selected["value"])
        selected_type = selected["type"]

        still_visible = any(
            normalize_value(item["value"]) == selected_value
            and item["type"] == selected_type
            for item in remaining_detections
        )

        if still_visible:
            selected_remaining.append(selected)

    selected_count = len(selected_detections)
    remaining_count = len(selected_remaining)
    protected_count = selected_count - remaining_count

    if selected_count > 0:
        protection_score = round(
            (protected_count / selected_count) * 100, 2
        )
    else:
        protection_score = 0

    verified = remaining_count == 0 and selected_count > 0

    return {
        "verified": verified,
        "status": "VERIFIED" if verified else "WARNING",
        "message": (
            "All selected sensitive items are no longer detectable."
            if verified
            else "Some selected sensitive information may still be visible."
        ),
        "selected_count": selected_count,
        "protected_count": protected_count,
        "remaining_count": remaining_count,
        "remaining_detections": selected_remaining,
        "protection_score": protection_score
    }
