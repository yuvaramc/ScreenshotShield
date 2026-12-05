
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

print("======================================")
print(" SCREENSHOTSHIELD - MODEL ACCURACY")
print("======================================")

# Load datasets
df1 = pd.read_csv("training_data.csv")
df2 = pd.read_csv("dataset/synthetic_data.csv")

df = pd.concat([df1, df2], ignore_index=True)

# Clean data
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

# TF-IDF vectorization
vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    strip_accents="unicode"
)

X_train_vectorized = vectorizer.fit_transform(X_train)
X_test_vectorized = vectorizer.transform(X_test)

# Train model
model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train_vectorized, y_train)

# Calculate accuracy
predictions = model.predict(X_test_vectorized)

accuracy = accuracy_score(y_test, predictions) * 100
error_rate = 100 - accuracy

print(f"\nModel Accuracy: {accuracy:.2f}%")
print(f"Error Rate: {error_rate:.2f}%")
print(f"Training Samples: {len(X_train)}")
print(f"Testing Samples: {len(X_test)}")

# Create visualization
plt.figure(figsize=(9, 6))

bars = plt.bar(
    ["Model Accuracy", "Error Rate"],
    [accuracy, error_rate],
    width=0.5
)

plt.title(
    "ScreenshotShield - Overall ML Model Accuracy",
    fontsize=16,
    fontweight="bold"
)

plt.ylabel("Percentage (%)")
plt.ylim(0, 110)

# Display percentages above bars
for bar, value in zip(bars, [accuracy, error_rate]):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 2,
        f"{value:.2f}%",
        ha="center",
        fontsize=12,
        fontweight="bold"
    )

plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

# Save chart
plt.savefig(
    "accuracy_chart.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nChart saved as accuracy_chart.png")

plt.show()
