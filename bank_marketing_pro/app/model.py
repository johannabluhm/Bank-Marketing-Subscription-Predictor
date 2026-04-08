"""Model loading and inference utilities.

Implements a thread-safe singleton loader that loads the trained pipeline and
metadata from disk once. Exposes `predict`, `get_status`, and `get_metadata`.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from threading import Lock
from datetime import datetime
from typing import List, Dict, Any, Optional

import joblib
import pandas as pd
from . import config

logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


class _ModelLoader:
    _instance: Optional["_ModelLoader"] = None
    _lock = Lock()

    def __init__(self, model_path: Path, metadata_path: Path):
        self.model_path = model_path
        self.metadata_path = metadata_path
        self.model = None
        self.metadata = None
        self.loaded_at: Optional[datetime] = None

    @classmethod
    def get_instance(cls) -> "_ModelLoader":
        """Return singleton instance, loading model/metadata on first call."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    model_path = config.MODEL_PATH
                    metadata_path = config.METADATA_PATH
                    loader = _ModelLoader(model_path, metadata_path)
                    loader._load()
                    cls._instance = loader
        return cls._instance

    def _load(self) -> None:
        """Load model and metadata from disk. Sets self.model and self.metadata.

        If files are missing, the loader leaves `model`/`metadata` as None and
        records the failure in the logs.
        """
        try:
            if not self.model_path.exists():
                logger.warning("Model file not found: %s", self.model_path)
                return

            logger.info("Loading model from %s", self.model_path)
            self.model = joblib.load(self.model_path)
            self.loaded_at = datetime.utcnow()

            if self.metadata_path.exists():
                with open(self.metadata_path, "r", encoding="utf-8") as fh:
                    self.metadata = json.load(fh)
            else:
                logger.warning("Metadata file not found: %s", self.metadata_path)

            logger.info("Model loaded successfully")
        except Exception as exc:  # keep broad to avoid crashing import
            logger.exception("Failed to load model: %s", exc)

    def is_loaded(self) -> bool:
        return self.model is not None


def get_status() -> Dict[str, Any]:
    """Return a small status dict about model loading state."""
    loader = _ModelLoader.get_instance()
    return {
        "loaded": loader.is_loaded(),
        "model_path": str(loader.model_path),
        "metadata_path": str(loader.metadata_path),
        "loaded_at": loader.loaded_at.isoformat() + "Z" if loader.loaded_at else None,
        "model_version": loader.metadata.get("model_version") if loader.metadata else None,
        "sklearn_version": loader.metadata.get("sklearn_version") if loader.metadata else None,
    }


def get_metadata() -> Optional[Dict[str, Any]]:
    loader = _ModelLoader.get_instance()
    return loader.metadata


def predict(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Predict on validated records.

    records: list of dicts matching the training features (validated by Pydantic
    earlier). Returns a dict with `predictions`, optional `probabilities`, and
    `metadata` (copied from saved metadata).
    """
    loader = _ModelLoader.get_instance()
    if not loader.is_loaded():
        raise RuntimeError("Model not loaded; cannot make predictions")

    # Create DataFrame and ensure columns match training set
    df = pd.DataFrame(records)

    expected_cols = []
    if loader.metadata:
        expected_cols = list(loader.metadata.get("numeric_features", [])) + list(
            loader.metadata.get("categorical_features", [])
        )

    # If metadata available, enforce expected columns
    if expected_cols:
        missing = [c for c in expected_cols if c not in df.columns]
        extra = [c for c in df.columns if c not in expected_cols]
        if missing:
            raise ValueError(f"Missing expected columns for prediction: {missing}")
        if extra:
            # strict: raise to mirror Pydantic extra='forbid' earlier
            raise ValueError(f"Unexpected extra columns in input: {extra}")

        # reorder columns to expected order
        df = df[expected_cols]

    # run prediction
    preds = loader.model.predict(df)

    result: Dict[str, Any] = {"predictions": [int(p) for p in preds]}

    # include probabilities when available
    if hasattr(loader.model, "predict_proba"):
        try:
            proba = loader.model.predict_proba(df)
            # if binary, take probability of positive class (assumed label 1)
            if proba.shape[1] == 2:
                pos = [float(x[1]) for x in proba]
            else:
                # otherwise, include max prob per row
                pos = [float(x.max()) for x in proba]
            result["probabilities"] = pos
        except Exception:
            logger.exception("predict_proba failed; skipping probabilities")

    # attach lightweight metadata
    result["metadata"] = (
        {
            k: loader.metadata.get(k)
            for k in ("created_at", "model_version", "sklearn_version")
        }
        if loader.metadata
        else None
    )
    return result
