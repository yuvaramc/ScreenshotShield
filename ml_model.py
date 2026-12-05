
import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)


print("\n======================================")
print("   SCREENSHOTSHIELD ML TRAINING")
print("======================================")


# =====================================
# 1. LOAD DATASETS
# =====================================

print("\nLoading datasets...")

original_data = pd.read_csv("training_data.csv")

additional_data = pd.read_csv(
    "dataset/synthetic_data.csv"
)

data = pd.concat(
    [original_data, additional_data],
    ignore_index=True
)


# =====================================
# 2. CLEAN DATA
# =====================================

data = data.dropna(subset=["text", "label"])

data["text"] = data["text"].astype(str).str.strip()

data["label"] = (
    data["label"]
    .astype(str)
    .str.strip()
    .str.upper()
)

data = data[data["text"] != ""]

data = data[data["label"] != ""]

data = data.drop_duplicates()

X = data["text"]
y = data["label"]


print("\nTotal dataset examples:", len(data))

print("\nCategory distribution:")

print(y.value_counts())


# Check whether each category has enough examples
category_counts = y.value_counts()

if len(category_counts) < 2:
    raise ValueError(
        "At least two different categories are required."
    )

if category_counts.min() < 2:
    raise ValueError(
        "Every category must contain at least two examples "
        "for stratified train-test splitting."
    )


# =====================================
# 3. TRAIN-TEST SPLIT
# =====================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y
)


print("\nTraining examples:", len(X_train))
print("Testing examples:", len(X_test))


# =====================================
# 4. BUILD ML PIPELINE
# =====================================

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            strip_accents="unicode"
        )
    ),

    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])


# =====================================
# 5. TRAIN MODEL
# =====================================

print("\nTraining Logistic Regression model...")

model.fit(X_train, y_train)

print("Model training completed successfully!")


# =====================================
# 6. MAKE PREDICTIONS
# =====================================

predictions = model.predict(X_test)


# =====================================
# 7. ACCURACY
# =====================================

accuracy = accuracy_score(
    y_test,
    predictions
)

print("\n======================================")
print("          MODEL ACCURACY")
print("======================================")

print("Accuracy:", round(accuracy * 100, 2), "%")


# =====================================
# 8. PRECISION, RECALL AND F1-SCORE
# =====================================

print("\n======================================")
print("       CLASSIFICATION REPORT")
print("======================================")

print(
    classification_report(
        y_test,
        predictions,
        labels=model.classes_,
        zero_division=0
    )
)


# =====================================
# 9. CONFUSION MATRIX
# =====================================

print("\n======================================")
print("          CONFUSION MATRIX")
print("======================================")

matrix = confusion_matrix(
    y_test,
    predictions,
    labels=model.classes_
)

confusion_df = pd.DataFrame(
    matrix,
    index=model.classes_,
    columns=model.classes_
)

print("\nRows = Actual Categories")
print("Columns = Predicted Categories\n")

print(confusion_df)


# =====================================
# 10. SAVE TRAINED MODEL
# =====================================

print("\nSaving trained model...")

with open("screenshotshield_model.pkl", "wb") as file:
    pickle.dump(model, file)


print("\nModel saved successfully!")

print("File: screenshotshield_model.pkl")


# =====================================
# 11. FINAL SUMMARY
# =====================================

print("\n======================================")
print("       TRAINING SUMMARY")
print("======================================")

print("Total examples:", len(data))
print("Training examples:", len(X_train))
print("Testing examples:", len(X_test))
print("Number of categories:", len(model.classes_))
print("Accuracy:", round(accuracy * 100, 2), "%")

print("\nCategories:")

for category in model.classes_:
    print("-", category)


print("\n======================================")
print("   SCREENSHOTSHIELD TRAINING DONE")
print("======================================")
