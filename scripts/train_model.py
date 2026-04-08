"""Convenience wrapper to run the training script from repository root.

Run this file as: python scripts/train_model.py
It will import and call the main() from the real script inside the package.
"""

import runpy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "bank_marketing_pro", "scripts", "train_bank_marketing.py")

if not os.path.exists(SCRIPT):
    print(f"Training script not found at {SCRIPT}")
    sys.exit(2)

# Execute the script in its own namespace
runpy.run_path(SCRIPT, run_name="__main__")
