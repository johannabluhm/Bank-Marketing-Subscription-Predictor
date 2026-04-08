"""Configuration constants for the Bank Marketing service.

Centralizes paths, default hyperparameters and server defaults so code
doesn't contain magic values.
"""

from pathlib import Path

# Base project package dir (bank_marketing_pro/)
BASE_DIR = Path(__file__).resolve().parents[1]

# Models directory and filenames
MODELS_DIR = BASE_DIR / "models"
MODEL_FILENAME = "bank_marketing_model.joblib"
METADATA_FILENAME = "bank_marketing_model_metadata.json"

MODEL_PATH = MODELS_DIR / MODEL_FILENAME
METADATA_PATH = MODELS_DIR / METADATA_FILENAME

# Training defaults
RANDOM_SEED = 42
RF_N_ESTIMATORS = 100

# Training split
TEST_SIZE = 0.2

# Dataset specifics
TARGET_COLUMN = "y"

# Server defaults
HOST = "127.0.0.1"
PORT = 8000

# Model metadata
MODEL_VERSION = "1.0.0"
