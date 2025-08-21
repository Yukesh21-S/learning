import io
import json
import os
from typing import List, Dict

import pandas as pd
import requests
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
import joblib

from app.config import settings
from app.ml.feature_engineering import build_features
from app.database import SessionLocal, engine, Base
from app.models.raw_record import RawRecord

# Ensure tables exist for standalone training runs
Base.metadata.create_all(bind=engine)


def fetch_csv_from_url(url: str, names: List[str] | None = None) -> pd.DataFrame:
    resp = requests.get(url, timeout=60)
    resp.raise_for_status()
    content = resp.content.decode('utf-8', errors='ignore')
    df = pd.read_csv(io.StringIO(content), header=0 if names is None else None, names=names)
    return df


def to_json_records(df: pd.DataFrame) -> List[Dict]:
    return json.loads(df.to_json(orient='records'))


def save_json(path: str, records: List[Dict]):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(records, f)


def store_records_in_db(records: List[Dict], source: str) -> int:
    session = SessionLocal()
    try:
        objs = [RawRecord(source=source, payload=rec) for rec in records]
        session.bulk_save_objects(objs)
        session.commit()
        return len(objs)
    finally:
        session.close()


def load_and_prepare_datasets() -> pd.DataFrame:
    frames: List[pd.DataFrame] = []

    # UCI Heart Disease (processed Cleveland) has no header
    heart_cols = [
        'age','sex','cp','trestbps','chol','fbs','restecg','thalach','exang','oldpeak','slope','ca','thal','num'
    ]
    if settings.uci_heart_disease_url:
        try:
            df_heart = fetch_csv_from_url(settings.uci_heart_disease_url, names=heart_cols)
            # Clean missing represented as '?'
            df_heart = df_heart.replace('?', pd.NA)
            # Define label: readmission proxy using 'num' > 0 as event surrogate
            df_heart['readmitted_30d'] = (pd.to_numeric(df_heart['num'], errors='coerce').fillna(0) > 0).astype(int)
            df_heart = df_heart.drop(columns=['num'])
            frames.append(df_heart)

            # Persist JSON to DB
            heart_records = to_json_records(df_heart)
            store_records_in_db(heart_records, source="uci_heart_disease")
        except Exception as e:
            print(f"Failed loading UCI Heart data: {e}")

    # Other datasets (CMS provider and MIMIC demo) typically require API keys or specific formats.
    # This placeholder attempts to fetch if URLs were configured and are public CSVs.
    if settings.cms_provider_data_url:
        try:
            df_cms = fetch_csv_from_url(settings.cms_provider_data_url)
            if 'readmitted_30d' not in df_cms.columns:
                # Heuristic proxy, mark zeros to avoid breaking pipeline
                df_cms['readmitted_30d'] = 0
            frames.append(df_cms)
            cms_records = to_json_records(df_cms)
            store_records_in_db(cms_records, source="cms_provider_data")
        except Exception as e:
            print(f"Failed loading CMS data: {e}")

    if settings.mimic_demo_url:
        try:
            df_mimic = fetch_csv_from_url(settings.mimic_demo_url)
            if 'readmitted_30d' not in df_mimic.columns:
                df_mimic['readmitted_30d'] = 0
            frames.append(df_mimic)
            mimic_records = to_json_records(df_mimic)
            store_records_in_db(mimic_records, source="mimic_demo")
        except Exception as e:
            print(f"Failed loading MIMIC demo data: {e}")

    if not frames:
        raise RuntimeError("No datasets loaded. Configure dataset URLs in environment.")

    df = pd.concat(frames, axis=0, ignore_index=True)

    # Save JSON snapshot
    records = to_json_records(df)
    save_json('data/ingested.json', records)

    return df


def train_and_save_model() -> Dict[str, float]:
    df = load_and_prepare_datasets()
    X, y = build_features(df)
    if y is None:
        raise RuntimeError("Label column 'readmitted_30d' missing after preparation")

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    clf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1, class_weight='balanced')
    clf.fit(X_train, y_train)

    proba = clf.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, proba)

    os.makedirs(os.path.dirname(settings.model_path), exist_ok=True)
    joblib.dump(clf, settings.model_path)

    return {"roc_auc": float(auc), "n_train": int(len(X_train)), "n_test": int(len(X_test))}


if __name__ == "__main__":
    metrics = train_and_save_model()
    print(metrics)