"""Proxy module so `uvicorn app.main:app` works from repo root.

This simply re-exports the FastAPI `app` created in
`bank_marketing_pro.app.main`.
"""

from bank_marketing_pro.app.main import app
