import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import joblib

# Paths
DATA_PATH = 'fake_job_postings.csv'
MODEL_OUTPUT_PATH = 'app/model_pipeline.joblib'

if not os.path.exists(DATA_PATH):
    print(f"✗ Error: Please download 'fake_job_postings.csv' and place it in this folder: {os.getcwd()}")
    exit(1)

print("1. Loading dataset...")
df = pd.read_csv(DATA_PATH)

print("2. Cleaning & Preprocessing data...")
all_cols = [
    'title', 'location', 'department', 'company_profile', 
    'description', 'requirements', 'benefits', 'employment_type', 
    'required_experience', 'required_education', 'industry', 'function'
]
for col in all_cols:
    df[col] = df[col].fillna('')

df['combined_text'] = (
    "Title: " + df['title'] + " | " +
    "Location: " + df['location'] + " | " +
    "Dept: " + df['department'] + " | " +
    "Profile: " + df['company_profile'] + " | " +
    "Description: " + df['description'] + " | " +
    "Requirements: " + df['requirements'] + " | " +
    "Benefits: " + df['benefits'] + " | " +
    "Type: " + df['employment_type'] + " | " +
    "Exp: " + df['required_experience'] + " | " +
    "Edu: " + df['required_education'] + " | " +
    "Industry: " + df['industry'] + " | " +
    "Function: " + df['function']
)

meta_cols = ['telecommuting', 'has_company_logo', 'has_questions']
X = df[['combined_text'] + meta_cols]
y = df['fraudulent']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

print("3. Training Model Pipeline (Random Forest)...")
preprocessor = ColumnTransformer(
    transformers=[
        ('text', TfidfVectorizer(max_features=15000, stop_words='english', ngram_range=(1, 2)), 'combined_text')
    ],
    remainder='passthrough'
)

model_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', RandomForestClassifier(
        n_estimators=150,
        class_weight='balanced_subsample',
        random_state=42,
        n_jobs=-1
    ))
])

model_pipeline.fit(X_train, y_train)
print("✓ Training completed!")

# Evaluate to find optimal threshold
print("4. Tuning Decision Threshold...")
from sklearn.metrics import precision_recall_curve
y_prob = model_pipeline.predict_proba(X_test)[:, 1]
precision, recall, thresholds = precision_recall_curve(y_test, y_prob)
f1_scores = 2 * (precision * recall) / (precision + recall + 1e-8)
best_idx = np.argmax(f1_scores)
best_threshold = float(thresholds[best_idx])

y_pred_opt = (y_prob >= best_threshold).astype(int)
print(f"Optimal Threshold: {best_threshold:.4f}")
print("--- Classification Report ---")
print(classification_report(y_test, y_pred_opt))

print(f"5. Saving model to {MODEL_OUTPUT_PATH}...")
os.makedirs(os.path.dirname(MODEL_OUTPUT_PATH), exist_ok=True)
save_package = {
    "pipeline": model_pipeline,
    "optimal_threshold": best_threshold
}
joblib.dump(save_package, MODEL_OUTPUT_PATH)
print("✓ Done! Model saved successfully. Restart your FastAPI server now.")
