#!/usr/bin/env python3
"""Train a RandomForest on the UCI Bank Marketing dataset.

This script attempts to load the dataset using `ucimlrepo` if available,
and falls back to downloading the UCI zip file directly.

It applies preprocessing: OneHot encoding for categorical features and
standard scaling for numeric features, wrapped in a ColumnTransformer inside
an sklearn Pipeline. Trained model and metadata are saved under `models/`.
"""

import json
import logging
from datetime import datetime
from io import BytesIO
import zipfile
import urllib.request
from pathlib import Path

from bank_marketing_pro.app import config

import pandas as pd
import joblib
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def load_with_ucimlrepo():
    try:
        import ucimlrepo
    except Exception:
        return None

    # try several known function names / approaches for safety
    try:
        # Some versions expose a helper called fetch_dataset
        if hasattr(ucimlrepo, "fetch_dataset"):
            logging.info("Loading dataset using ucimlrepo.fetch_dataset('bank')")
            data = ucimlrepo.fetch_dataset("bank")
            # if it returns a pandas DataFrame directly
            if isinstance(data, pd.DataFrame):
                return data
            # if it returns a dict with 'data' key
            if isinstance(data, dict) and "data" in data:
                return pd.DataFrame(data["data"])
    except Exception:
        logging.exception("ucimlrepo fetch attempt failed")

    return None


def download_from_ucI():
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/00222/bank.zip"
    logging.info(f"Downloading dataset from {url}")
    with urllib.request.urlopen(url) as resp:
        data = resp.read()

    z = zipfile.ZipFile(BytesIO(data))
    # bank-full.csv is the full dataset
    name = "bank-full.csv"
    with z.open(name) as f:
        df = pd.read_csv(f, sep=";")
    return df


def load_dataset():
    df = load_with_ucimlrepo()
    if df is not None:
        logging.info("Loaded dataset using ucimlrepo")
        return df

    logging.info("Falling back to direct UCI download")
    df = download_from_ucI()
    return df


def preprocess_and_train(
    df, model_path, metadata_path, random_state: int | None = None
):
    # ensure target exists
    target_col = config.TARGET_COLUMN
    if target_col not in df.columns:
        raise ValueError(f"Expected target column '{target_col}' in dataset")

    # basic cleanup: strip whitespace from string columns
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].where(df[c].isna(), df[c].astype(str).str.strip())

    X = df.drop(columns=[target_col]).copy()
    y = df[target_col].map({"yes": 1, "no": 0})

    # infer numeric and categorical
    numeric_features = X.select_dtypes(include=["number"]).columns.tolist()

    # try converting object/string columns that are mostly numeric
    for col in [c for c in X.columns if c not in numeric_features]:
        try:
            conv = pd.to_numeric(X[col], errors="coerce")
            # if majority of values converted to numeric, treat as numeric
            if conv.notna().sum() >= 0.5 * len(conv):
                X[col] = conv
                numeric_features.append(col)
        except Exception:
            # leave as categorical
            pass

    categorical_features = [c for c in X.columns if c not in numeric_features]

    logging.info(f"Numeric features: {numeric_features}")
    logging.info(f"Categorical features: {categorical_features}")

    # build preprocessing + model pipeline
    numeric_transformer = StandardScaler()

    # OneHotEncoder parameter name changed across scikit-learn versions.
    try:
        cat_encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:
        cat_encoder = OneHotEncoder(handle_unknown="ignore", sparse=False)

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", cat_encoder, categorical_features),
        ],
        remainder="drop",
        sparse_threshold=0,
    )

    if random_state is None:
        random_state = config.RANDOM_SEED

    clf = RandomForestClassifier(
        n_estimators=config.RF_N_ESTIMATORS, random_state=random_state, n_jobs=-1
    )

    pipe = Pipeline(steps=[("preprocessor", preprocessor), ("classifier", clf)])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=config.TEST_SIZE, random_state=random_state, stratify=y
    )

    logging.info("Fitting pipeline (this may take a few minutes) ...")
    pipe.fit(X_train, y_train)

    y_pred = pipe.predict(X_test)

    metrics = {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision_macro": float(
            precision_score(y_test, y_pred, average="macro", zero_division=0)
        ),
        "recall_macro": float(
            recall_score(y_test, y_pred, average="macro", zero_division=0)
        ),
        "f1_macro": float(f1_score(y_test, y_pred, average="macro", zero_division=0)),
    }

    logging.info(f"Evaluation metrics: {metrics}")

    # ensure output dir exists
    mpath = Path(model_path)
    mpath.parent.mkdir(parents=True, exist_ok=True)

    # Save trained pipeline
    joblib.dump(pipe, str(mpath))
    logging.info(f"Saved model pipeline to {mpath}")

    meta_path = Path(metadata_path)
    metadata = {
        "created_at": datetime.utcnow().isoformat() + "Z",
        "model_path": str(mpath.resolve()),
        "model_version": config.MODEL_VERSION,
        "sklearn_version": sklearn.__version__,
        "metrics": metrics,
        "model_params": pipe.named_steps["classifier"].get_params(),
        "numeric_features": numeric_features,
        "categorical_features": categorical_features,
    }

    meta_path.parent.mkdir(parents=True, exist_ok=True)
    with open(meta_path, "w", encoding="utf-8") as fh:
        json.dump(metadata, fh, indent=2, ensure_ascii=False)

    logging.info(f"Saved metadata to {meta_path}")
    return metrics


def main():
    model_path = config.MODEL_PATH
    metadata_path = config.METADATA_PATH

    df = load_dataset()
    if df is None:
        logging.error("Failed to load dataset via ucimlrepo and fallback; aborting")
        return

    metrics = preprocess_and_train(df, model_path, metadata_path)
    logging.info("Training complete.")
    print(json.dumps({"status": "ok", "metrics": metrics}, indent=2))


if __name__ == "__main__":
    main()
