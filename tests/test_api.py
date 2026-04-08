from fastapi.testclient import TestClient

from bank_marketing_pro.app import model as model_module
from bank_marketing_pro.app.main import app


def sample_record():
    return {
        "age": 41,
        "job": "admin.",
        "marital": "married",
        "education": "secondary",
        "default": "no",
        "balance": 1787,
        "housing": "no",
        "loan": "no",
        "contact": "cellular",
        "day": 5,
        "month": "may",
        "duration": 261,
        "campaign": 1,
        "pdays": -1,
        "previous": 0,
        "poutcome": "unknown",
    }


def test_health_returns_200():
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data.get("status") == "ok"
    assert "model" in data
    assert "sklearn_version" in data["model"]
    assert "model_version" in data["model"]


def test_predict_valid_returns_prediction():
    client = TestClient(app)
    payload = {"records": [sample_record()]}
    resp = client.post("/predict", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert "predictions" in data
    assert isinstance(data["predictions"], list)
    assert len(data["predictions"]) == 1


def test_predict_invalid_payload_returns_422():
    client = TestClient(app)
    bad = sample_record()
    bad["unexpected_field"] = "bad"
    payload = {"records": [bad]}
    resp = client.post("/predict", json=payload)
    assert resp.status_code == 422


def test_info_returns_metadata():
    client = TestClient(app)
    resp = client.get("/info")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "metadata" in data
    assert isinstance(data["metadata"], dict)


def test_predict_model_absent_returns_503(monkeypatch):
    # Force get_status to report model not loaded
    monkeypatch.setattr(
        model_module,
        "get_status",
        lambda: {"loaded": False, "model_path": "x", "metadata_path": "y"},
    )
    client = TestClient(app)
    payload = {"records": [sample_record()]}
    resp = client.post("/predict", json=payload)
    assert resp.status_code == 503


def test_info_model_absent_returns_503(monkeypatch):
    monkeypatch.setattr(
        model_module,
        "get_status",
        lambda: {"loaded": False, "model_path": "x", "metadata_path": "y"},
    )
    client = TestClient(app)
    resp = client.get("/info")
    assert resp.status_code == 503
