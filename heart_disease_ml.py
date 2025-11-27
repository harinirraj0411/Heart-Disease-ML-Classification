# ===============================
# Project 2: Heart Disease ML Classification
# ===============================

# Step 1: Import libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# -------------------------------
# Step 2: Load dataset
# -------------------------------
df = pd.read_csv("heart.csv")  # Update path if needed
print("Dataset shape:", df.shape)
print(df.head())
print(df.info())
print(df.describe())
print("Missing values:\n", df.isnull().sum())

# -------------------------------
# Step 3: Data Cleaning
# -------------------------------
# Fill missing values if any
df.fillna(df.mean(), inplace=True)

# Optional: Encode categorical variables if needed (most Kaggle datasets are numeric)
# df = pd.get_dummies(df, drop_first=True)

# -------------------------------
# Step 4: Split features and target
# -------------------------------
X = df.drop('target', axis=1)
y = df['target']

# Standardize features (good for SVM)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Split train/test
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.2, random_state=42
)

# -------------------------------
# Step 5: Train Models
# -------------------------------

# 5a: Logistic Regression
lr = LogisticRegression(max_iter=1000)
lr.fit(X_train, y_train)
y_pred_lr = lr.predict(X_test)

# 5b: Random Forest
rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)
y_pred_rf = rf.predict(X_test)

# 5c: Support Vector Machine
svm_model = SVC()
svm_model.fit(X_train, y_train)
y_pred_svm = svm_model.predict(X_test)

# -------------------------------
# Step 6: Evaluate Models
# -------------------------------
models = {
    "Logistic Regression": y_pred_lr,
    "Random Forest": y_pred_rf,
    "SVM": y_pred_svm
}

for name, preds in models.items():
    print(f"\n===== {name} =====")
    print("Accuracy:", accuracy_score(y_test, preds))
    print("\nClassification Report:\n", classification_report(y_test, preds))
    print("Confusion Matrix:\n", confusion_matrix(y_test, preds))

# -------------------------------
# Step 7: Compare Accuracies
# -------------------------------
results = pd.DataFrame({
    "Model": list(models.keys()),
    "Accuracy": [accuracy_score(y_test, preds) for preds in models.values()]
})

print("\nModel Accuracy Comparison:\n", results)

# -------------------------------
# Step 8: Feature Importance (Optional for Random Forest)
# -------------------------------
feat_importances = pd.Series(rf.feature_importances_, index=X.columns)
plt.figure(figsize=(8,6))
feat_importances.nlargest(10).plot(kind='barh')
plt.title("Top 10 Important Features")
plt.show()
