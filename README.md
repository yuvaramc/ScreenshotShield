# ScreenshotShield

### Your Privacy, Our Priority — Share Screenshots, Not Your Secrets.

ScreenshotShield is an AI-powered screenshot privacy protection system that detects sensitive information in screenshots and allows users to selectively redact private data before sharing images.

It combines Optical Character Recognition (OCR), rule-based detection, and Machine Learning to identify potentially sensitive information and protect it using image redaction.

---

## 1. Problem Statement

Screenshots frequently contain sensitive personal information such as email addresses, phone numbers, financial details, and identification numbers.

Sharing screenshots without removing this information can expose users to privacy risks.

Manually hiding sensitive information is time-consuming and may result in accidental data exposure.

ScreenshotShield aims to automate this process by detecting sensitive information and allowing users to selectively hide it before sharing screenshots.

## 2. Objectives

- Automatically extract text from screenshots using OCR.
- Detect sensitive information using pattern-based detection.
- Classify extracted text using Machine Learning.
- Identify different categories of sensitive information.
- Assign risk levels to detected information.
- Allow users to select specific information for redaction.
- Generate protected screenshots.
- Verify whether selected information remains detectable after redaction.
- Provide downloadable protected images.

## 3. Key Features

1. **Screenshot Upload:** Upload PNG, JPG, and JPEG images.
2. **OCR Text Extraction:** Extract text using Tesseract OCR.
3. **Sensitive Information Detection:** Identify emails, phone numbers, PAN patterns, Aadhaar-like numbers, UPI IDs, transaction IDs, and account numbers.
4. **Machine Learning Classification:** Classify extracted text into eight categories.
5. **Risk Assessment:** Assign risk levels to detected information.
6. **Selective Redaction:** Choose which sensitive information to hide.
7. **Before-and-After Comparison:** View original and protected screenshots.
8. **Redaction Verification:** Re-scan protected screenshots to check whether selected information remains detectable.
9. **Privacy Protection Score:** Display an OCR-based protection score.
10. **Download:** Download the protected screenshot.

## 4. Technologies Used

| Technology          | Purpose                    |
| ------------------- | -------------------------- |
| Python              | Backend programming        |
| Flask               | Web application framework  |
| HTML                | Web page structure         |
| CSS                 | User interface styling     |
| JavaScript          | Frontend interactions      |
| Tesseract OCR       | Text extraction            |
| Pytesseract         | Python integration for OCR |
| Pillow              | Image processing           |
| Scikit-learn        | Machine Learning           |
| TF-IDF              | Text feature extraction    |
| Logistic Regression | Text classification        |
| Pandas              | Dataset processing         |
| NumPy               | Numerical operations       |

## 5. Machine Learning Model

ScreenshotShield uses a Logistic Regression classifier with a TF-IDF text vectorization pipeline.

The model classifies extracted text into eight categories:

- EMAIL
- PHONE
- PAN
- AADHAAR
- UPI
- TRANSACTION
- ACCOUNT
- SAFE

The training process combines the original training dataset and additional synthetic examples.

### Model Evaluation

The latest training run produced:

- Total examples: 221
- Training examples: 165
- Testing examples: 56
- Number of categories: 8
- Test accuracy: 100%

**Note:** This accuracy is based on a small synthetic test split. It should not be interpreted as guaranteed real-world performance.

## 6. System Workflow

1. User uploads a screenshot.
2. OCR extracts text from the image.
3. Sensitive information detector identifies potential private data.
4. Machine Learning classifies extracted text.
5. Risk assessment assigns risk levels.
6. User selects information to hide.
7. Redaction module covers selected information.
8. Verification module scans the protected screenshot.
9. Privacy Protection Score is calculated.
10. User downloads the protected screenshot.

## 7. Project Structure

```text
ScreenshotShield/
│
├── app.py
├── ocr_engine.py
├── detector.py
├── redactor.py
├── verifier.py
├── ml_model.py
├── test_ml.py
├── test_detector.py
├── test_ocr.py
├── test_redactor.py
│
├── training_data.csv
├── screenshotshield_model.pkl
│
├── dataset/
│   └── synthetic_data.csv
│
├── test_cases/
│   ├── test_case_2.png
│   ├── duplicate_test.png
│   └── close_values_test.png
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── uploads/
│
└── README.md
```

## 8. Installation and Execution

### Prerequisites

- Python 3
- Visual Studio Code
- Tesseract OCR
- Required Python libraries

### Step 1: Activate Virtual Environment

```powershell
.venv\Scripts\activate
```

### Step 2: Install Dependencies

```powershell
pip install Flask Pillow pytesseract scikit-learn pandas numpy
```

### Step 3: Train the Machine Learning Model

```powershell
python ml_model.py
```

### Step 4: Run the Application

```powershell
python app.py
```

### Step 5: Open in Browser

```text
http://127.0.0.1:5000
```

## 9. Testing and Results

The following tests have been performed:

| Test                            | Result |
| ------------------------------- | ------ |
| Screenshot upload               | Passed |
| OCR extraction                  | Passed |
| Sensitive information detection | Passed |
| ML classification test          | Passed |
| Risk classification             | Passed |
| Selective redaction             | Passed |
| Duplicate information test      | Passed |
| Close-values test               | Passed |
| Redaction verification          | Passed |
| Protected image download        | Passed |
| Invalid file upload             | Passed |

### Sample Protection Results

- Normal screenshot: 6 selected items protected.
- Selective redaction: 2 selected items protected.
- Duplicate test: 4 selected detections protected.
- Close-values test: 5 selected detections protected.

## 10. Limitations

- OCR may fail to recognize unclear, distorted, or very small text.
- Pattern-based detection supports specific formats and may miss unusual formats.
- Machine Learning performance depends on the quality and diversity of training data.
- Verification is based on OCR and supported pattern detection.
- The Privacy Protection Score does not guarantee complete removal of all sensitive information.

## 11. Future Enhancements

- Support additional image formats.
- Improve detection using larger and more diverse datasets.
- Explore deep learning-based text detection.
- Add multilingual OCR support.
- Improve detection of handwritten information.
- Add advanced privacy analysis.
- Develop a mobile-friendly version.
- Improve detection and verification for complex screenshots.

## 12. Conclusion

ScreenshotShield provides an automated approach to screenshot privacy protection by combining OCR, Machine Learning, pattern-based detection, and selective image redaction.

It helps users identify potentially sensitive information and protect selected details before sharing screenshots.

The system demonstrates how Artificial Intelligence and image processing can be applied to improve digital privacy.

---

**Project Name:** ScreenshotShield  
**Project Type:** AI/ML and Full Stack Web Application  
**Backend:** Python Flask  
**Machine Learning:** TF-IDF and Logistic Regression  
**OCR Engine:** Tesseract OCR

## 📸 Project Screenshots

### 1. Screenshot Upload Interface

![Upload Interface](screenshots/01-home-upload.webp)

### 2. Smart Detection and AI Analysis

![AI Detection](screenshots/02-detection-and-ai.webp)

### 3. Safe Redaction and Privacy Protection

![Safe Redaction](screenshots/03-redaction-and-footer.webp)
