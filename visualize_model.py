
import pickle
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pandas as pd

print("SCREENSHOTSHIELD - CONFUSION MATRIX")

# Load the same datasets used for model training
df1 = pd.read_csv("training_data.csv")
df2 = pd.read_csv("dataset/synthetic_data.csv")

df = pd.concat([df1, df2], ignore_index=True)

df = df.dropna()
df["text"] = df["text"].astype(str).str.strip()
df["label"] = df["label"].astype(str).str.strip().str.upper()
df = df.drop_duplicates(subset=["text", "label"])
df = df[df["text"] != ""]

X = df["text"]
y = df["label"]

# Use the same split settings as ml_model.py
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# Train the model using the same pipeline settings
vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    strip_accents="unicode"
)

X_train_vectorized = vectorizer.fit_transform(X_train)
X_test_vectorized = vectorizer.transform(X_test)

model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train_vectorized, y_train)

# Predict test examples
y_pred = model.predict(X_test_vectorized)

# Create confusion matrix
labels = sorted(y.unique())

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

# Plot heatmap
plt.figure(figsize=(11, 8))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="RdPu",
    xticklabels=labels,
    yticklabels=labels
)

plt.title(
    "ScreenshotShield - ML Confusion Matrix",
    fontsize=16,
    fontweight="bold"
)

plt.xlabel("Predicted Category", fontsize=12)
plt.ylabel("Actual Category", fontsize=12)

plt.tight_layout()

# Save visualization
plt.savefig(
    "confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nConfusion matrix saved as confusion_matrix.png")

plt.show()
