"""FastAPI application exposing /predict, /health, and /info.

Uses a lifespan to ensure the model is loaded once at startup. If the model
is not available, endpoints return HTTP 503 as required.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from . import model as model_module
from .schemas import PredictionRequest, PredictionResponse

logger = logging.getLogger("bank_marketing_api")
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Trigger model loading on startup. model_module.get_status() calls the
    # loader and will have attempted to load the artifact once.
    status = model_module.get_status()
    if not status.get("loaded"):
        logger.warning("Model not loaded at startup: %s", status)
    else:
        logger.info("Model loaded at startup: %s", status)

    yield

    # on shutdown: nothing special for now


app = FastAPI(title="Bank Marketing Prediction API", lifespan=lifespan)


@app.post("/predict", response_model=PredictionResponse)
async def predict(req: PredictionRequest):
    """Return predictions for validated records.

    Returns HTTP 503 if the model is not available.
    """
    status = model_module.get_status()
    if not status.get("loaded"):
        raise HTTPException(status_code=503, detail="Model artifact not available")

    records = [r.model_dump() for r in req.records]
    try:
        result = model_module.predict(records)
    except ValueError as exc:
        # input mismatch or validation issue relative to saved metadata
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        # model not loaded or other runtime issue
        raise HTTPException(status_code=503, detail=str(exc))
    except Exception as exc:
        logger.exception("Prediction failed: %s", exc)
        raise HTTPException(status_code=500, detail="Internal prediction error")

    return JSONResponse(content=result)


@app.get("/health")
async def health() -> Any:
    """Simple health endpoint that returns 200 if model is loaded, 503 otherwise."""
    status = model_module.get_status()
    if status.get("loaded"):
        return {"status": "ok", "model": status}
    raise HTTPException(
        status_code=503, detail={"status": "model_unavailable", "model": status}
    )


@app.get("/info")
async def info() -> Any:
    """Return model metadata and load status. Returns 503 if model not available."""
    status = model_module.get_status()
    if not status.get("loaded"):
        raise HTTPException(status_code=503, detail="Model artifact not available")

    metadata = model_module.get_metadata()
    return {"status": "ok", "model": status, "metadata": metadata}
