import os
import joblib
import numpy as np
from app.config import settings


_model_cache = None


def load_model():
    global _model_cache
    if _model_cache is None:
        if not os.path.exists(settings.model_path):
            raise FileNotFoundError(f"Model not found at {settings.model_path}. Train the model first.")
        _model_cache = joblib.load(settings.model_path)
    return _model_cache


def predict_readmission_risk(admission_id: int) -> float:
    # In a complete implementation, we would join patient+admission features
    # For now, simulate or use model default with zero vector
    model = load_model()
    # Build a minimal zero feature vector of the expected shape
    n_features = getattr(model, 'n_features_in_', None)
    if n_features is None:
        return float(np.random.rand())
    X = np.zeros((1, n_features))
    proba = model.predict_proba(X)[0, 1]
    return float(proba)