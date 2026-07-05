import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pandas as pd
import joblib

app = FastAPI(
    title="verifyJob API",
    description="API & Web App to predict if a job posting is Real or Fake.",
    version="1.0"
)

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Path to files
BASE_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(BASE_DIR, "model_pipeline.joblib")

model_pipeline = None
optimal_threshold = 0.5  # Default threshold

# Try loading the model on startup
if os.path.exists(MODEL_PATH):
    try:
        model_data = joblib.load(MODEL_PATH)
        if isinstance(model_data, dict) and "pipeline" in model_data:
            model_pipeline = model_data["pipeline"]
            optimal_threshold = model_data.get("optimal_threshold", 0.5)
            print(f"✓ Model pipeline successfully loaded with Optimal Threshold: {optimal_threshold:.4f}")
        else:
            model_pipeline = model_data
            print("✓ Model pipeline loaded (no threshold configuration found, using default 0.5).")
    except Exception as e:
        print(f"✗ Error loading model pipeline: {str(e)}")
else:
    print(f"⚠ Warning: {MODEL_PATH} not found. Running in DEMO/MOCK mode.")


class JobPostingInput(BaseModel):
    title: str
    company_profile: str
    description: str
    requirements: str
    benefits: str
    telecommuting: int
    has_company_logo: int
    has_questions: int


# Serve HTML Frontend
@app.get("/")
def read_root():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))

# Serve CSS Styling
@app.get("/style.css")
def get_style():
    return FileResponse(os.path.join(BASE_DIR, "style.css"))

# Serve JavaScript Orchestration
@app.get("/app.js")
def get_js():
    return FileResponse(os.path.join(BASE_DIR, "app.js"))



@app.post("/predict")
def predict_job(job_input: JobPostingInput):
    # Combine ALL text fields exactly like the new training model
    combined_text = (
        f"Title: {job_input.title} | "
        f"Profile: {job_input.company_profile} | "
        f"Description: {job_input.description} | "
        f"Requirements: {job_input.requirements} | "
        f"Benefits: {job_input.benefits}"
    )

    data_dict = {
        "combined_text": [combined_text],
        "telecommuting": [job_input.telecommuting],
        "has_company_logo": [job_input.has_company_logo],
        "has_questions": [job_input.has_questions]
    }
    input_df = pd.DataFrame(data_dict)

    if model_pipeline is not None:
        try:
            # Predict probabilities
            probabilities = model_pipeline.predict_proba(input_df)[0]
            fake_prob = float(probabilities[1])  # Probability of class 1 (Fake)
            
            # Apply optimal threshold instead of hardcoded 0.5
            prediction = 1 if fake_prob >= optimal_threshold else 0
            confidence = fake_prob if prediction == 1 else (1.0 - fake_prob)
            
            return {
                "prediction": "Fake" if prediction == 1 else "Real",
                "fraudulent": prediction,
                "confidence": confidence,
                "confidence_percentage": round(confidence * 100, 2),
                "demo_mode": False
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

    else:
        # Demo / Fallback mode if model hasn't been uploaded yet
        # Simple rule-based mock for testing before uploading model:
        # Fake jobs often lack company logos, have "urgent" in title, or require no experience but pay high.
        is_fake = False
        reasons = []

        if job_input.has_company_logo == 0:
            reasons.append("No company logo provided")
        if "urgent" in job_input.title.lower() or "money" in job_input.description.lower():
            is_fake = True
            reasons.append("Contains suspicious keywords like 'urgent' or 'money'")
        
        # If there's no company profile, it's also common in fake listings
        if len(job_input.company_profile.strip()) < 10:
            reasons.append("Empty or extremely short company profile")

        prediction_val = 1 if (is_fake or len(reasons) >= 2) else 0
        confidence_val = 0.82 if prediction_val == 1 else 0.74

        return {
            "prediction": "Fake" if prediction_val == 1 else "Real",
            "fraudulent": prediction_val,
            "confidence": confidence_val,
            "confidence_percentage": round(confidence_val * 100, 2),
            "demo_mode": True,
            "demo_reasons": reasons,
            "info": "This prediction is generated via mock heuristics because the ML model file 'model_pipeline.joblib' is not yet present in the app folder."
        }
