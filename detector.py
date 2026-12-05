
import re
import pickle
import os


# Load the trained ML model
MODEL_PATH = "screenshotshield_model.pkl"

ml_model = None

if os.path.exists(MODEL_PATH):
    try:
        with open(MODEL_PATH, "rb") as file:
            ml_model = pickle.load(file)

        print("ScreenshotShield ML model loaded successfully!")

    except Exception as error:
        print("ML Model Loading Error:", error)


def get_ml_prediction(text):
    """
    Classify text using the trained ML model.
    This prediction is supplementary.
    """

    if ml_model is None:
        return {
            "ml_prediction": "UNAVAILABLE",
            "ml_confidence": None
        }

    try:
        prediction = ml_model.predict([text])[0]

        probabilities = ml_model.predict_proba([text])[0]

        confidence = max(probabilities) * 100

        return {
            "ml_prediction": prediction,
            "ml_confidence": round(float(confidence), 2)
        }

    except Exception as error:
        print("ML Prediction Error:", error)

        return {
            "ml_prediction": "ERROR",
            "ml_confidence": None
        }


def get_context(text, start, end):
    """
    Get the complete line containing a detection.
    """

    line_start = text.rfind("\n", 0, start) + 1

    line_end = text.find("\n", end)

    if line_end == -1:
        line_end = len(text)

    return text[line_start:line_end].strip()


def detect_sensitive_info(text):

    detections = []

    patterns = [
        {
            "type": "Email Address",
            "pattern": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
            "risk": "MEDIUM"
        },
        {
            "type": "Phone Number",
            "pattern": r"\b(?:\+91[\s-]?)?[6-9]\d{9}\b",
            "risk": "MEDIUM"
        },
        {
            "type": "PAN Pattern",
            "pattern": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
            "risk": "HIGH"
        },
        {
            "type": "Aadhaar-like Number",
            "pattern": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
            "risk": "HIGH"
        },
        {
            "type": "Transaction ID",
            "pattern": r"\bTXN[A-Za-z0-9-]{6,}\b",
            "risk": "MEDIUM"
        },
        {
            "type": "Possible API Key",
            "pattern": r"\b(?:sk-[A-Za-z0-9_-]{16,}|AKIA[A-Z0-9]{16})\b",
            "risk": "HIGH"
        }
    ]

    # Detect standard patterns
    email_matches = list(re.finditer(
        patterns[0]["pattern"], text
    ))

    for item in patterns:

        for match in re.finditer(item["pattern"], text):

            # Aadhaar-like numbers require nearby context
            if item["type"] == "Aadhaar-like Number":

                nearby = text[
                    max(0, match.start() - 35):match.start()
                ]

                if not re.search(
                    r"aadhaar|uid",
                    nearby,
                    re.IGNORECASE
                ):
                    continue

            context = get_context(
                text,
                match.start(),
                match.end()
            )

            ml_result = get_ml_prediction(context)

            detections.append({
                "type": item["type"],
                "value": match.group(),
                "start": match.start(),
                "end": match.end(),
                "risk": item["risk"],
                **ml_result
            })

    # Detect UPI IDs, excluding email addresses
    upi_pattern = r"\b[A-Za-z0-9._-]+@[A-Za-z]{2,}\b"

    for match in re.finditer(upi_pattern, text):

        overlaps_email = any(
            match.start() < email.end()
            and match.end() > email.start()
            for email in email_matches
        )

        if not overlaps_email:

            context = get_context(
                text,
                match.start(),
                match.end()
            )

            ml_result = get_ml_prediction(context)

            detections.append({
                "type": "UPI ID",
                "value": match.group(),
                "start": match.start(),
                "end": match.end(),
                "risk": "MEDIUM",
                **ml_result
            })

    # Detect account numbers using nearby labels
    account_pattern = r"\b\d{9,18}\b"

    for match in re.finditer(account_pattern, text):

        previous_text = text[
            max(0, match.start() - 35):match.start()
        ]

        has_account_label = re.search(
            r"(?:account|acct|a/c)\s*(?:number|no\.?|#)?\s*[:=-]?\s*$",
            previous_text,
            re.IGNORECASE
        )

        if has_account_label:

            context = get_context(
                text,
                match.start(),
                match.end()
            )

            ml_result = get_ml_prediction(context)

            detections.append({
                "type": "Possible Account Number",
                "value": match.group(),
                "start": match.start(),
                "end": match.end(),
                "risk": "HIGH",
                **ml_result
            })

    # Remove duplicate detections
    unique_detections = {}

    for item in detections:

        key = (
            item["type"],
            item["start"],
            item["end"]
        )

        unique_detections[key] = item

    return sorted(
        unique_detections.values(),
        key=lambda item: item["start"]
    )
