# app.py
import streamlit as st
import os
import joblib
from urllib.parse import urlparse

MODEL_FILE = "phishing_model.joblib"
DATA_FILE = "phishing_site_urls.csv"

st.set_page_config(page_title="AI-Powered Phishing URL Detector", layout="centered", page_icon="🛡️")
st.title("🧠 AI-Powered Phishing URL Detector")
st.markdown("Enter a website URL to detect phishing attempts automatically.")

def extract_features_list(url):
    # Must match ordering in train_model.build_feature_frame
    parsed = urlparse(url if url.startswith(("http://", "https://")) else "http://" + url)
    hostname = parsed.netloc
    path = parsed.path or ""
    u = url.lower()
    feats = [
        len(url),
        len(hostname),
        len(path),
        hostname.count("."),
        int("@" in url),
        int(u.startswith("https")),
        hostname.count("-"),
        path.count("/"),
        int("//" in url.replace("http://", "").replace("https://", "")),
        int(any(part.isdigit() for part in hostname.split(".")))
    ]
    return feats

def load_or_train_model():
    # Try to load model; if fails, train automatically
    if os.path.exists(MODEL_FILE):
        try:
            data = joblib.load(MODEL_FILE)
            if isinstance(data, dict) and 'model' in data and 'features' in data:
                return data['model'], data['features']
            # if payload format unexpected, retrain
            st.warning("Model file format unexpected — retraining model.")
        except Exception as e:
            st.warning("Could not load model (corrupted or incompatible). Retraining model.")
    # Auto-train by importing train_model and calling train()
    try:
        import train_model
        with st.spinner("Training model (this may take ~30s)..."):
            payload = train_model.train(csv_path=DATA_FILE, model_path=MODEL_FILE)
        model = payload['model']
        features = payload['features']
        return model, features
    except Exception as e:
        st.error(f"Failed to train model automatically: {e}")
        st.stop()

model, feature_names = load_or_train_model()

# Input area
url_input = st.text_input("🔗 Enter URL :", value="https://www.google.com")

if st.button("🔍 Analyze URL"):
    if not url_input.strip():
        st.warning("Please enter a URL.")
    else:
        try:
            feats = extract_features_list(url_input)
            # Ensure features length matches
            if len(feats) != len(feature_names):
                st.error("Feature mismatch: model expects a different feature vector. Retrain with consistent code.")
            else:
                import numpy as np
                X = [feats]
                pred = model.predict(X)[0]
                proba = model.predict_proba(X)[0][1] if hasattr(model, "predict_proba") else None
                if pred == 1:
                    if proba is not None:
                        st.error(f"⚠️ Phishing Website Detected (Probability {proba:.2f})")
                    else:
                        st.error("⚠️ Phishing Website Detected")
                else:
                    if proba is not None:
                        st.success(f"✅ Legitimate Website (Confidence {1-proba:.2f})")
                    else:
                        st.success("✅ Legitimate Website")
        except Exception as e:
            st.error(f"Error during prediction: {e}")

st.caption("Developed by Harini Raj | AI Security Project")
