
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report

print("======================================")
print(" SCREENSHOTSHIELD - MODEL METRICS")
print("======================================")

# Load both datasets
df1 = pd.read_csv("training_data.csv")
df2 = pd.read_csv("dataset/synthetic_data.csv")

df = pd.concat([df1, df2], ignore_index=True)

# Clean dataset
df = df.dropna()
df["text"] = df["text"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.upper()
df = df.drop_duplicates(subset=["text", "label"])
df = df[df["text"] != ""]

X = df["text"]
y = df["label"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# TF-IDF feature extraction
vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    strip_accents="unicode"
)

X_train_vectorized = vectorizer.fit_transform(X_train)
X_test_vectorized = vectorizer.transform(X_test)

# Train Logistic Regression
model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train_vectorized, y_train)

# Predictions
y_pred = model.predict(X_test_vectorized)

# Classification report
report = classification_report(
    y_test,
    y_pred,
    output_dict=True,
    zero_division=0
)

# Extract category metrics
categories = sorted(y.unique())

precision = [report[c]["precision"] for c in categories]
recall = [report[c]["recall"] for c in categories]
f1 = [report[c]["f1-score"] for c in categories]

# Display results
print("\nCATEGORY-WISE PERFORMANCE\n")

for i, category in enumerate(categories):
    print(f"{category}")
    print(f"Precision: {precision[i] * 100:.2f}%")
    print(f"Recall:    {recall[i] * 100:.2f}%")
    print(f"F1-Score:  {f1[i] * 100:.2f}%")
    print("--------------------------------")

# Create grouped bar chart
positions = range(len(categories))
width = 0.25

plt.figure(figsize=(13, 7))

plt.bar(
    [p - width for p in positions],
    precision,
    width,
    label="Precision"
)

plt.bar(
    positions,
    recall,
    width,
    label="Recall"
)

plt.bar(
    [p + width for p in positions],
    f1,
    width,
    label="F1-Score"
)

plt.title(
    "ScreenshotShield - ML Performance Comparison",
    fontsize=16,
    fontweight="bold"
)

plt.xlabel("Sensitive Information Categories")
plt.ylabel("Performance Score")

plt.xticks(list(positions), categories)
plt.ylim(0, 1.1)

plt.legend()
plt.grid(axis="y", alpha=0.3)

plt.tight_layout()

# Save chart
plt.savefig(
    "metrics_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nChart saved as metrics_comparison.png")

plt.show()
