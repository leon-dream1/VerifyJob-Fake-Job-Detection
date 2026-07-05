# verifyJob

An end-to-end Machine Learning-powered job posting verification system designed to detect fraudulent job descriptions.

Developed by **Leon**.

---

## 🚀 Features

- **Double-Layered Hybrid Classifier**: Analyzes job posting text (using TF-IDF Vectorization) combined with metadata indicators (presence of logo, application questions, and remote-work indicators).
- **Optimal Threshold Tuning**: Evaluates decision curves dynamically to maximize the F1-Score and Recall for detecting fake jobs, reducing False Negatives.
- **Unified Single-Service Server**: The FastAPI backend serves both the machine learning predictions REST API and the elegant single-page web application.
- **Minimalist & Classy UI**: Premium responsive dashboard supporting Light/Dark modes, interactive quick test samples, and real-time visualization of prediction confidence.
- **Deployment Ready**: Fully configured configuration and `.gitignore` optimized for immediate free hosting on platforms like Render.

---

## 🛠️ Technology Stack

- **Machine Learning**: Python, Scikit-Learn, Joblib, Pandas, NumPy
- **Backend Service**: FastAPI, Uvicorn, Pydantic
- **Frontend Dashboard**: Semantic HTML5, CSS3 Custom Variables (Light/Dark themes), Vanilla JavaScript ES6, FontAwesome Icons

---

## 📁 File Structure

```text
├── app/
│   ├── main.py                     # FastAPI backend & static server
│   ├── requirements.txt            # Python dependencies
│   ├── index.html                  # Main Web UI dashboard
│   ├── style.css                   # Minimalist CSS styling
│   ├── app.js                      # UI orchestration & API caller
│   └── model_pipeline.joblib       # Trained ML Pipeline artifact (Kaggle/Local output)
├── kaggle_training.ipynb           # Model training Jupyter Notebook (for Kaggle)
├── train_local.py                  # Local Python script to train the model instantly on CPU
├── .gitignore                      # Git exclusion rules
└── README.md                       # Documentation
```

---

## 💻 Local Setup & Execution

### 1. Train the Classifier
You can train the model locally on your CPU in 10-20 seconds:
1. Download the `fake_job_postings.csv` dataset from [Kaggle](https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction).
2. Place the CSV file in the root folder of this project.
3. Run the training script:
   ```bash
   python train_local.py
   ```
   This will train the Random Forest pipeline, calculate the optimal threshold, and save the package file inside `app/model_pipeline.joblib`.

### 2. Start the FastAPI Server
1. Create a virtual environment and activate it:
   ```bash
   # Windows Git Bash:
   python -m venv venv
   source venv/Scripts/activate
   ```
2. Install Python dependencies:
   ```bash
   pip install -r app/requirements.txt
   ```
3. Run the development server:
   ```bash
   python -m uvicorn app.main:app --reload
   ```
4. Access the web dashboard at `http://127.0.0.1:8000` in your web browser.

---

## 🌐 Deploying to Render (Free)

1. Push this directory structure to a new repository on your **GitHub** account.
2. Sign in to **[Render](https://render.com/)** and create a new **Web Service**.
3. Link your GitHub repository.
4. Set the following settings:
   - **Runtime**: `Python`
   - **Build Command**: `pip install -r app/requirements.txt`
   - **Start Command**: `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Click **Deploy Web Service**. Render will spin up the server, compile dependencies, load the serialized model, and serve the application live!
