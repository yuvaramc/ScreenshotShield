
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix

print("======================================")
print(" SCREENSHOTSHIELD - ERROR ANALYSIS")
print("======================================")

# Load both datasets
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

# Recreate the same training and testing split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)

# TF-IDF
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

# Predict
predictions = model.predict(X_test_vectorized)

# Create results table
results = pd.DataFrame({
    "Actual": y_test.values,
    "Predicted": predictions,
    "Text": X_test.values
})

# Display all incorrect predictions
errors = results[results["Actual"] != results["Predicted"]]

print("\nALL INCORRECT PREDICTIONS")
print("--------------------------------------")

if errors.empty:
    print("No incorrect predictions found!")
else:
    for _, row in errors.iterrows():
        print("\nActual:", row["Actual"])
        print("Predicted:", row["Predicted"])
        print("Text:", row["Text"])
        print("--------------------------------------")

# Specifically inspect UPI errors
upi_errors = results[
    (results["Actual"] == "UPI") &
    (results["Predicted"] == "TRANSACTION")
]

print("\nUPI MISCLASSIFIED AS TRANSACTION")
print("--------------------------------------")

if upi_errors.empty:
    print("No UPI-to-TRANSACTION errors found.")
else:
    print(upi_errors[["Actual", "Predicted", "Text"]].to_string(index=False))

# Save diagnostic results
errors.to_csv("model_errors.csv", index=False)

print("\nDiagnostic results saved to model_errors.csv")
print("\nERROR ANALYSIS COMPLETED!")
