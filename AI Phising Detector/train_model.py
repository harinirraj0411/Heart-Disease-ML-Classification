# train_model.py
import os
import pandas as pd
from urllib.parse import urlparse
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
import joblib

CSV_NAME = "phishing_site_urls.csv"
MODEL_NAME = "phishing_model.joblib"

def create_sample_dataset(path=CSV_NAME):
    """Creates a tiny balanced sample dataset if none exists."""
    sample = [
        ("https://www.google.com", "good"),
        ("https://www.microsoft.com", "good"),
        ("https://www.amazon.in", "good"),
        ("https://www.wikipedia.org", "good"),
        ("http://paypal-login-update.com", "bad"),
        ("http://secure-google-login.xyz", "bad"),
        ("http://facebook-verify-account.tk", "bad"),
        ("http://amazon-prime-free-gift.ru", "bad"),
    ]
    df = pd.DataFrame(sample, columns=["URL", "Label"])
    df.to_csv(path, index=False)
    print(f"Created sample dataset at '{path}' (8 rows).")

def load_dataset(path=CSV_NAME):
    if not os.path.exists(path):
        print(f"Dataset '{path}' not found. Creating a small sample dataset for quick testing.")
        create_sample_dataset(path)
    df = pd.read_csv(path)
    # Try to normalize column names (some datasets use lowercase)
    cols = {c.lower(): c for c in df.columns}
    if 'url' in cols and cols['url'] != 'URL':
        df.rename(columns={cols['url']: 'URL'}, inplace=True)
    if 'label' in cols and cols['label'] != 'Label':
        df.rename(columns={cols['label']: 'Label'}, inplace=True)
    # Keep only needed columns
    if 'URL' not in df.columns or 'Label' not in df.columns:
        raise ValueError("CSV must have 'URL' and 'Label' columns.")
    df = df[['URL', 'Label']].dropna().drop_duplicates().reset_index(drop=True)
    # Normalize label values
    df['Label'] = df['Label'].astype(str).str.strip().str.lower()
    # Map common label names to 0/1
    mapping = {}
    # common positive (phishing) tokens
    mapping.update({k: 1 for k in ['bad', 'phishing', 'malicious', '1', 'true', 'y']})
    mapping.update({k: 0 for k in ['good', 'legitimate', 'benign', '0', 'false', 'n']})
    df['label_bin'] = df['Label'].map(lambda x: mapping.get(x, None))
    # If some labels could not be mapped, try binary numeric conversion
    if df['label_bin'].isnull().any():
        try:
            df['label_bin'] = df['Label'].astype(int)
        except Exception:
            # As a fallback, treat unknown as 'bad' if string contains 'phish'
            df['label_bin'] = df.apply(lambda r: 1 if 'phish' in r['Label'] else (0 if 'good' in r['Label'] else 0), axis=1)
    return df

def extract_features(url: str):
    url = str(url)
    parsed = urlparse(url if url.startswith(("http://", "https://")) else "http://" + url)
    hostname = parsed.netloc
    path = parsed.path or ""
    u = url.lower()
    # Feature dictionary
    return {
        "url_len": len(url),
        "hostname_len": len(hostname),
        "path_len": len(path),
        "num_dots": hostname.count("."),
        "has_at": int("@" in url),
        "starts_https": int(u.startswith("https")),
        "num_hyphen": hostname.count("-"),
        "num_subdirs": path.count("/"),
        # double slash after domain (suspicious) — remove protocol then check
        "double_slash": int("//" in url.replace("http://", "").replace("https://", "")),
        # numeric hostname (IP based) is suspicious
        "has_ip": int(any(part.isdigit() for part in hostname.split(".")))
    }

def build_feature_frame(df):
    feat_list = [extract_features(u) for u in df['URL']]
    X = pd.DataFrame(feat_list)
    return X

def train(csv_path=CSV_NAME, model_path=MODEL_NAME, test_size=0.2, random_state=42):
    print("Loading dataset...")
    df = load_dataset(csv_path)
    print(f"Dataset loaded. Examples: {len(df)} (good:{(df['label_bin']==0).sum()}, bad:{(df['label_bin']==1).sum()})")
    X = build_feature_frame(df)
    y = df['label_bin']
    # If dataset is tiny or single-class, we still proceed but inform user
    if len(df) < 10:
        print("WARNING: dataset is very small — results will not generalize.")
    # If only one class present, raise helpful error
    if len(set(y.tolist())) == 1:
        print("WARNING: only one class present in labels. Model will behave badly. Check your CSV labels.")
    # Train-test split (stratify if possible)
    stratify = y if len(set(y.tolist())) > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, stratify=stratify, random_state=random_state)
    print("Training RandomForestClassifier...")
    clf = RandomForestClassifier(n_estimators=150, max_depth=12, random_state=random_state, n_jobs=-1)
    clf.fit(X_train, y_train)
    pred = clf.predict(X_test)
    probs = clf.predict_proba(X_test)[:, 1] if hasattr(clf, "predict_proba") else None
    print("\nEvaluation:")
    try:
        print(classification_report(y_test, pred))
    except Exception as e:
        print("Could not print classification report:", e)
    if probs is not None:
        try:
            print("ROC AUC:", roc_auc_score(y_test, probs))
        except Exception:
            pass
    # Save model and feature names
    payload = {"model": clf, "features": X.columns.tolist()}
    joblib.dump(payload, model_path)
    print(f"\nModel saved to '{model_path}' (contains model + feature list).")
    return payload

if __name__ == "__main__":
    train()
