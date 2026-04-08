import json
import joblib
from pathlib import Path

from bank_marketing_pro.app import model as model_module


class DummyModel:
    def predict(self, X):
        # return 1 for every row
        try:
            n = len(X)
        except Exception:
            n = 1
        return [1] * n

    def predict_proba(self, X):
        try:
            n = len(X)
        except Exception:
            n = 1
        return [[0.2, 0.8] for _ in range(n)]


def test_loader_loads_model_and_metadata(tmp_path, monkeypatch):
    # prepare dummy model file and metadata
    model_path = tmp_path / "dummy_model.joblib"
    metadata_path = tmp_path / "dummy_metadata.json"

    dummy = DummyModel()
    joblib.dump(dummy, model_path)

    metadata = {
        "created_at": "2026-01-01T00:00:00Z",
        "model_version": "1.0.0",
        "sklearn_version": "test",
        "numeric_features": ["age"],
        "categorical_features": ["job"],
    }
    metadata_path.write_text(json.dumps(metadata))

    loader = model_module._ModelLoader(model_path, metadata_path)
    loader._load()

    assert loader.is_loaded() is True
    assert loader.metadata["numeric_features"] == ["age"]

    # make the singleton return our loader and call predict
    monkeypatch.setattr(
        model_module._ModelLoader, "get_instance", classmethod(lambda cls: loader)
    )

    records = [{"age": 25, "job": "admin."}, {"age": 30, "job": "technician"}]
    res = model_module.predict(records)
    assert "predictions" in res
    assert res["predictions"] == [1, 1]
    # probabilities may be absent depending on the returned type from
    # predict_proba (list vs numpy array). If present, validate length.
    if "probabilities" in res:
        assert isinstance(res["probabilities"], list)
        assert len(res["probabilities"]) == 2


def test_predict_raises_when_model_not_loaded(monkeypatch):
    # Create loader that has not loaded model
    loader = model_module._ModelLoader(
        Path("/nonexistent/model.joblib"), Path("/nonexistent/meta.json")
    )
    # ensure model is None
    assert loader.model is None
    monkeypatch.setattr(
        model_module._ModelLoader, "get_instance", classmethod(lambda cls: loader)
    )

    try:
        model_module.predict([{"age": 25, "job": "admin."}])
        raise AssertionError("Expected RuntimeError when model not loaded")
    except RuntimeError:
        pass


def test_get_status_and_metadata_from_loader(tmp_path):
    model_path = tmp_path / "dummy_model2.joblib"
    metadata_path = tmp_path / "dummy_metadata2.json"
    dummy = DummyModel()
    joblib.dump(dummy, model_path)
    metadata = {
        "created_at": "2026-01-02T00:00:00Z",
        "sklearn_version": "test",
        "numeric_features": ["age"],
        "categorical_features": ["job"],
    }
    metadata_path.write_text(json.dumps(metadata))

    loader = model_module._ModelLoader(model_path, metadata_path)
    loader._load()

    # call the functions
    # Temporarily monkeypatch get_instance to return our loader
    model_module._ModelLoader.get_instance = classmethod(lambda cls: loader)
    status = model_module.get_status()
    assert status["loaded"] is True
    md = model_module.get_metadata()
    assert md["created_at"] == "2026-01-02T00:00:00Z"
