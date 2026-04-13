import os
import requests
import joblib

MODEL_URL = "PASTE_YOUR_SUPABASE_URL_HERE"
MODEL_PATH = "saved_model/full_pipeline.pkl"

pipeline = None

def load_model():
    global pipeline

    if pipeline:
        return pipeline

    os.makedirs("saved_model", exist_ok=True)

    if not os.path.exists(MODEL_PATH):
        print("Downloading model...")

        r = requests.get(MODEL_URL, stream=True)
        with open(MODEL_PATH, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)

        print("Model downloaded")

    pipeline = joblib.load(MODEL_PATH)

    print("Model loaded")
    return pipeline