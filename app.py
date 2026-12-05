
from flask import Flask, render_template, request, jsonify, send_from_directory
from PIL import Image
from werkzeug.utils import secure_filename
import os
import pytesseract

from ocr_engine import extract_text
from detector import detect_sensitive_info
from redactor import redact_image
from verifier import verify_redaction

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Temporarily store selected detections for verification.
# This is kept in memory while the Flask server is running.
verification_records = {}


@app.route("/")
def home():
    return render_template("index.html")


# =====================================
# UPLOAD AND SCAN SCREENSHOT
# =====================================

@app.route("/upload", methods=["POST"])
def upload_image():

    if "image" not in request.files:
        return jsonify({"error": "No image selected"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    try:
        image = Image.open(file.stream)

        if image.format not in ["PNG", "JPEG"]:
            return jsonify({
                "error": "Only PNG and JPG images are allowed"
            }), 400

        image.verify()
        file.stream.seek(0)

        filename = secure_filename(file.filename)

        if not filename:
            return jsonify({"error": "Invalid filename"}), 400

        save_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        file.save(save_path)

        extracted_text = extract_text(save_path)
        detections = detect_sensitive_info(extracted_text)

        return jsonify({
            "message": "Image uploaded and scanned successfully!",
            "filename": filename,
            "extracted_text": extracted_text,
            "detections": detections,
            "total_detections": len(detections)
        })

    except Exception as error:
        print("Upload Error:", error)

        return jsonify({
            "error": "Unable to process this image"
        }), 400


# =====================================
# SELECTIVE SCREENSHOT REDACTION
# =====================================

@app.route("/redact", methods=["POST"])
def protect_screenshot():

    data = request.get_json(silent=True) or {}

    filename = secure_filename(data.get("filename", ""))

    if not filename:
        return jsonify({"error": "Invalid filename"}), 400

    image_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    if not os.path.isfile(image_path):
        return jsonify({
            "error": "Uploaded image not found"
        }), 404

    try:

        # Re-extract text and detections
        extracted_text = extract_text(image_path)
        detections = detect_sensitive_info(extracted_text)

        # Read selected detection indices
        selected_indices = data.get("selected_indices")

        if selected_indices is not None:

            if not isinstance(selected_indices, list):
                return jsonify({
                    "error": "Invalid selection format"
                }), 400

            if len(selected_indices) == 0:
                return jsonify({
                    "error": "Please select at least one item to redact"
                }), 400

            if not all(
                isinstance(index, int) and not isinstance(index, bool)
                for index in selected_indices
            ):
                return jsonify({
                    "error": "Invalid detection selection"
                }), 400

            if len(set(selected_indices)) != len(selected_indices):
                return jsonify({
                    "error": "Duplicate detection selections are not allowed"
                }), 400

            if any(
                index < 0 or index >= len(detections)
                for index in selected_indices
            ):
                return jsonify({
                    "error": "Selected detection does not exist"
                }), 400

            selected_detections = [
                detections[index] for index in selected_indices
            ]

        else:
            selected_detections = detections

        if not selected_detections:
            return jsonify({
                "error": "No sensitive information available to redact"
            }), 400

        # Generate protected filename
        protected_filename = "protected_" + filename

        output_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            protected_filename
        )

        # Redact selected information
        redact_image(
            image_path,
            detections,
            output_path,
            selected_indices
        )

        selected_count = len(selected_detections)

        # Store selected items for verification
        verification_records[protected_filename] = selected_detections

        return jsonify({
            "message": "Screenshot protected successfully!",
            "protected_filename": protected_filename,
            "download_url": "/download/" + protected_filename,
            "preview_url": "/preview/" + protected_filename,
            "selected_count": selected_count
        })

    except Exception as error:

        print("Redaction Error:", error)

        return jsonify({
            "error": "Unable to protect screenshot"
        }), 500


# =====================================
# VERIFY PROTECTED SCREENSHOT
# =====================================

@app.route("/verify/<filename>", methods=["GET"])
def verify_protected_screenshot(filename):

    filename = secure_filename(filename)

    if not filename.startswith("protected_"):
        return jsonify({
            "error": "Invalid protected filename"
        }), 400

    image_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    if not os.path.isfile(image_path):
        return jsonify({
            "error": "Protected image not found"
        }), 404

    try:

        selected_detections = verification_records.get(filename)

        if selected_detections is None:
            return jsonify({
                "error": "Verification record not found. Please protect the screenshot again."
            }), 404

        verification_result = verify_redaction(
            image_path,
            selected_detections
        )

        return jsonify(verification_result)

    except Exception as error:

        print("Verification Error:", error)

        return jsonify({
            "error": "Unable to verify protected screenshot"
        }), 500


# =====================================
# PREVIEW PROTECTED SCREENSHOT
# =====================================

@app.route("/preview/<filename>", methods=["GET"])
def preview_protected(filename):

    filename = secure_filename(filename)

    if not filename.startswith("protected_"):
        return jsonify({
            "error": "Invalid preview filename"
        }), 400

    image_path = os.path.join(
        os.path.abspath(app.config["UPLOAD_FOLDER"]),
        filename
    )

    if not os.path.isfile(image_path):
        return jsonify({
            "error": "Protected image not found"
        }), 404

    return send_from_directory(
        os.path.abspath(app.config["UPLOAD_FOLDER"]),
        filename,
        as_attachment=False
    )


# =====================================
# DOWNLOAD PROTECTED SCREENSHOT
# =====================================

@app.route("/download/<filename>", methods=["GET"])
def download_protected(filename):

    filename = secure_filename(filename)

    if not filename.startswith("protected_"):
        return jsonify({
            "error": "Invalid download file"
        }), 400

    return send_from_directory(
        os.path.abspath(app.config["UPLOAD_FOLDER"]),
        filename,
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(debug=True)
