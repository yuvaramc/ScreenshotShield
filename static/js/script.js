const imageInput = document.getElementById("imageInput");
const previewContainer = document.getElementById("previewContainer");
const imagePreview = document.getElementById("imagePreview");
const fileName = document.getElementById("fileName");

const scanSummary = document.getElementById("scanSummary");

let currentPreviewURL = null;
let uploadedFilename = null;
let currentDetections = [];

let resultsContainer = document.getElementById("scanResults");

if (!resultsContainer) {
  resultsContainer = document.createElement("div");
  resultsContainer.id = "scanResults";
  previewContainer.insertAdjacentElement("afterend", resultsContainer);
}

// =====================================
// UPDATE PRIVACY SUMMARY DASHBOARD
// =====================================

function updateScanSummary(detections) {
  const total = detections.length;

  const high = detections.filter(
    (item) => (item.risk || "").toUpperCase() === "HIGH",
  ).length;

  const medium = detections.filter(
    (item) => (item.risk || "").toUpperCase() === "MEDIUM",
  ).length;

  const low = detections.filter(
    (item) => (item.risk || "").toUpperCase() === "LOW",
  ).length;

  document.getElementById("totalCount").textContent = total;
  document.getElementById("highCount").textContent = high;
  document.getElementById("mediumCount").textContent = medium;
  document.getElementById("lowCount").textContent = low;

  scanSummary.hidden = false;
}

// =====================================
// IMAGE UPLOAD AND SCANNING
// =====================================

imageInput.addEventListener("change", async function () {
  const file = this.files[0];

  if (!file) return;

  const allowedTypes = ["image/png", "image/jpeg"];

  if (!allowedTypes.includes(file.type)) {
    alert("Please select a PNG or JPG image.");
    this.value = "";
    return;
  }

  if (file.size > 10 * 1024 * 1024) {
    alert("Image size must be less than 10 MB.");
    this.value = "";
    return;
  }

  if (currentPreviewURL) {
    URL.revokeObjectURL(currentPreviewURL);
  }

  currentPreviewURL = URL.createObjectURL(file);

  imagePreview.src = currentPreviewURL;
  fileName.textContent = "Uploading: " + file.name;

  previewContainer.style.display = "block";

  resultsContainer.replaceChildren();

  scanSummary.hidden = true;

  uploadedFilename = null;
  currentDetections = [];

  const formData = new FormData();
  formData.append("image", file);

  try {
    const response = await fetch("/upload", {
      method: "POST",
      body: formData,
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || "Upload failed.");
    }

    uploadedFilename = result.filename;
    currentDetections = result.detections || [];

    fileName.textContent = result.message;

    // UPDATE DASHBOARD
    updateScanSummary(currentDetections);

    // SCAN RESULTS HEADING
    const heading = document.createElement("h2");
    heading.textContent = "Screenshot Scan Results";
    resultsContainer.appendChild(heading);

    const total = document.createElement("h3");

    total.textContent =
      "Total sensitive items detected: " + result.total_detections;

    resultsContainer.appendChild(total);

    const detectionHeading = document.createElement("h3");

    detectionHeading.textContent = "Select Information to Redact";

    resultsContainer.appendChild(detectionHeading);

    if (currentDetections.length === 0) {
      const noResults = document.createElement("p");

      noResults.textContent = "No sensitive information detected.";

      resultsContainer.appendChild(noResults);
    } else {
      const instructions = document.createElement("p");

      instructions.textContent =
        "Select the information you want to hide. " +
        "All items are selected by default.";

      resultsContainer.appendChild(instructions);

      // SELECT ALL BUTTON
      const selectAllButton = document.createElement("button");

      selectAllButton.textContent = "Select All";
      selectAllButton.type = "button";

      resultsContainer.appendChild(selectAllButton);

      // DESELECT ALL BUTTON
      const deselectAllButton = document.createElement("button");

      deselectAllButton.textContent = "Deselect All";
      deselectAllButton.type = "button";

      resultsContainer.appendChild(deselectAllButton);

      // SELECTED COUNTER
      const selectedCounter = document.createElement("p");

      selectedCounter.id = "selectedCounter";

      resultsContainer.appendChild(selectedCounter);

      // DETECTION LIST
      const list = document.createElement("ul");

      list.id = "detectionList";

      currentDetections.forEach((item, index) => {
        const listItem = document.createElement("li");

        const checkbox = document.createElement("input");

        checkbox.type = "checkbox";
        checkbox.checked = true;
        checkbox.className = "detection-checkbox";
        checkbox.dataset.index = index;

        const label = document.createElement("label");

        // DETECTION INFORMATION
        const details = document.createElement("span");

        details.textContent =
          item.type +
          ": " +
          item.value +
          " | ML: " +
          (item.ml_prediction || "UNAVAILABLE") +
          " | Confidence: " +
          (item.ml_confidence !== null && item.ml_confidence !== undefined
            ? item.ml_confidence + "%"
            : "Unavailable");

        // RISK LEVEL BADGE
        const riskBadge = document.createElement("span");

        const risk = (item.risk || "UNCLASSIFIED").toUpperCase();

        riskBadge.textContent = risk + " RISK";
        riskBadge.className = "risk-badge";

        if (risk === "HIGH") {
          riskBadge.classList.add("risk-high");
        } else if (risk === "MEDIUM") {
          riskBadge.classList.add("risk-medium");
        } else if (risk === "LOW") {
          riskBadge.classList.add("risk-low");
        } else {
          riskBadge.textContent = risk;
        }

        label.appendChild(checkbox);
        label.appendChild(details);
        label.appendChild(riskBadge);

        listItem.appendChild(label);
        list.appendChild(listItem);
      });

      resultsContainer.appendChild(list);

      // UPDATE SELECTED COUNTER
      function updateSelectedCounter() {
        const checkboxes = list.querySelectorAll(".detection-checkbox");

        const selectedCount = Array.from(checkboxes).filter(
          (checkbox) => checkbox.checked,
        ).length;

        selectedCounter.textContent =
          "Selected items: " + selectedCount + " / " + currentDetections.length;
      }

      // INDIVIDUAL CHECKBOX CHANGE
      list.addEventListener("change", function (event) {
        if (event.target.classList.contains("detection-checkbox")) {
          updateSelectedCounter();
        }
      });

      // SELECT ALL
      selectAllButton.addEventListener("click", function () {
        list.querySelectorAll(".detection-checkbox").forEach((checkbox) => {
          checkbox.checked = true;
        });

        updateSelectedCounter();
      });

      // DESELECT ALL
      deselectAllButton.addEventListener("click", function () {
        list.querySelectorAll(".detection-checkbox").forEach((checkbox) => {
          checkbox.checked = false;
        });

        updateSelectedCounter();
      });

      updateSelectedCounter();
    }

    // OCR EXTRACTED TEXT
    const ocrHeading = document.createElement("h3");

    ocrHeading.textContent = "Extracted Text (OCR)";

    resultsContainer.appendChild(ocrHeading);

    const extractedText = document.createElement("pre");

    extractedText.textContent =
      result.extracted_text || "No text could be extracted.";

    resultsContainer.appendChild(extractedText);

    // PROTECT BUTTON
    const protectButton = document.createElement("button");

    protectButton.textContent = "Protect Selected Information";
    protectButton.id = "protectButton";

    resultsContainer.appendChild(protectButton);

    protectButton.addEventListener("click", protectScreenshot);
  } catch (error) {
    fileName.textContent = "Scanning failed.";

    resultsContainer.textContent = error.message;

    alert(error.message);
  }
});

// =====================================
// BEFORE AND AFTER IMAGE COMPARISON
// =====================================

function displayImageComparison(previewURL) {
  const comparisonSection = document.createElement("section");

  comparisonSection.id = "imageComparison";

  const heading = document.createElement("h2");

  heading.textContent = "Before and After Protection";

  comparisonSection.appendChild(heading);

  const comparisonContainer = document.createElement("div");

  comparisonContainer.style.display = "flex";
  comparisonContainer.style.flexWrap = "wrap";
  comparisonContainer.style.gap = "20px";
  comparisonContainer.style.marginTop = "15px";

  // ORIGINAL IMAGE
  const originalCard = document.createElement("div");

  originalCard.style.flex = "1 1 280px";
  originalCard.style.minWidth = "0";

  const originalHeading = document.createElement("h3");

  originalHeading.textContent = "Original Screenshot";

  const originalImage = document.createElement("img");

  originalImage.src = currentPreviewURL;
  originalImage.alt = "Original screenshot";

  originalImage.style.width = "100%";
  originalImage.style.maxHeight = "450px";
  originalImage.style.objectFit = "contain";
  originalImage.style.border = "1px solid #cccccc";
  originalImage.style.borderRadius = "10px";

  originalCard.appendChild(originalHeading);
  originalCard.appendChild(originalImage);

  // PROTECTED IMAGE
  const protectedCard = document.createElement("div");

  protectedCard.style.flex = "1 1 280px";
  protectedCard.style.minWidth = "0";

  const protectedHeading = document.createElement("h3");

  protectedHeading.textContent = "Protected Screenshot";

  const protectedImage = document.createElement("img");

  protectedImage.src = previewURL;
  protectedImage.alt = "Protected screenshot";

  protectedImage.style.width = "100%";
  protectedImage.style.maxHeight = "450px";
  protectedImage.style.objectFit = "contain";
  protectedImage.style.border = "1px solid #cccccc";
  protectedImage.style.borderRadius = "10px";

  protectedCard.appendChild(protectedHeading);
  protectedCard.appendChild(protectedImage);

  comparisonContainer.appendChild(originalCard);
  comparisonContainer.appendChild(protectedCard);

  comparisonSection.appendChild(comparisonContainer);

  resultsContainer.appendChild(comparisonSection);
}

// =====================================
// SELECTIVE SCREENSHOT PROTECTION
// =====================================

async function protectScreenshot() {
  if (!uploadedFilename) {
    alert("Please upload a screenshot first.");
    return;
  }

  const checkboxes = document.querySelectorAll(".detection-checkbox");

  const selectedIndices = Array.from(checkboxes)
    .filter((checkbox) => checkbox.checked)
    .map((checkbox) => Number(checkbox.dataset.index));

  if (selectedIndices.length === 0) {
    alert("Please select at least one item to redact.");
    return;
  }

  const protectButton = document.getElementById("protectButton");

  protectButton.disabled = true;
  protectButton.textContent = "Protecting...";

  try {
    const response = await fetch("/redact", {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        filename: uploadedFilename,
        selected_indices: selectedIndices,
      }),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.error || "Redaction failed.");
    }

    // SUCCESS MESSAGE
    const successMessage = document.createElement("p");

    successMessage.textContent =
      result.message + " Selected items: " + result.selected_count;

    resultsContainer.appendChild(successMessage);

    // IMAGE COMPARISON
    displayImageComparison(result.preview_url);

    // DOWNLOAD LINK
    const downloadLink = document.createElement("a");

    downloadLink.href = result.download_url;

    downloadLink.textContent = "Download Protected Screenshot";

    downloadLink.download = result.protected_filename;

    resultsContainer.appendChild(downloadLink);

    protectButton.textContent = "Screenshot Protected!";

    // REDACTION VERIFICATION
    const verificationHeading = document.createElement("h3");

    verificationHeading.textContent = "Redaction Verification";

    resultsContainer.appendChild(verificationHeading);

    const verificationMessage = document.createElement("p");

    verificationMessage.textContent = "Verifying protected screenshot...";

    resultsContainer.appendChild(verificationMessage);

    const verificationNote = document.createElement("p");

    verificationNote.textContent =
      "Verification checks the items you selected for redaction. " +
      "Other unselected information may remain visible.";

    resultsContainer.appendChild(verificationNote);

    try {
      const verifyResponse = await fetch(
        "/verify/" + encodeURIComponent(result.protected_filename),
      );

      const verification = await verifyResponse.json();

      if (!verifyResponse.ok) {
        throw new Error(verification.error || "Verification failed.");
      }

      verificationMessage.textContent =
        verification.status + ": " + verification.message;

      // =====================================
      // PRIVACY PROTECTION SCORE
      // =====================================

      const scoreSection = document.createElement("div");

      scoreSection.className = "protection-score";

      const scoreHeading = document.createElement("h3");

      scoreHeading.textContent = "Privacy Protection Score";

      const scoreValue = document.createElement("h2");

      scoreValue.textContent = verification.protection_score + "%";

      const scoreDescription = document.createElement("p");

      scoreDescription.textContent =
        verification.protected_count +
        " out of " +
        verification.selected_count +
        " selected items are no longer detectable.";

      const progressContainer = document.createElement("div");

      progressContainer.style.width = "100%";
      progressContainer.style.height = "14px";
      progressContainer.style.background = "#49313F";
      progressContainer.style.borderRadius = "20px";
      progressContainer.style.overflow = "hidden";
      progressContainer.style.margin = "15px 0";

      const progressBar = document.createElement("div");

      progressBar.style.width = verification.protection_score + "%";

      progressBar.style.height = "100%";
      progressBar.style.background = "#65C9A5";
      progressBar.style.borderRadius = "20px";
      progressBar.style.transition = "width 0.5s ease";

      progressContainer.appendChild(progressBar);

      scoreSection.appendChild(scoreHeading);
      scoreSection.appendChild(scoreValue);
      scoreSection.appendChild(scoreDescription);
      scoreSection.appendChild(progressContainer);

      resultsContainer.appendChild(scoreSection);

      // SHOW SELECTED ITEMS STILL DETECTABLE
      if (verification.remaining_count > 0) {
        const remainingHeading = document.createElement("h4");

        remainingHeading.textContent = "Selected information still detected:";

        resultsContainer.appendChild(remainingHeading);

        const remainingList = document.createElement("ul");

        verification.remaining_detections.forEach((item) => {
          const listItem = document.createElement("li");

          listItem.textContent = item.type + ": " + item.value;

          remainingList.appendChild(listItem);
        });

        resultsContainer.appendChild(remainingList);
      }

      const limitationNote = document.createElement("p");

      limitationNote.textContent =
        "Note: This score is based on OCR and supported pattern detection. " +
        "It does not guarantee that all sensitive information has been removed.";

      resultsContainer.appendChild(limitationNote);
    } catch (error) {
      verificationMessage.textContent =
        "Verification could not be completed: " + error.message;
    }
  } catch (error) {
    alert(error.message);

    protectButton.disabled = false;

    protectButton.textContent = "Protect Selected Information";
  }
}
