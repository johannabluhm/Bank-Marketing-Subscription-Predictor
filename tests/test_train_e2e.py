import json

from bank_marketing_pro.scripts import train_bank_marketing as t
from bank_marketing_pro.app import config


def test_train_saves_artifacts(tmp_path, monkeypatch):
    # make training fast for the test
    monkeypatch.setattr(config, "RF_N_ESTIMATORS", 5)
    monkeypatch.setattr(config, "TEST_SIZE", 0.2)
    monkeypatch.setattr(config, "RANDOM_SEED", 0)

    # load dataset (this will download if not cached)
    df = t.load_dataset()
    # use small sample to speed up training
    small = df.sample(n=200, random_state=0)

    model_path = tmp_path / "model.joblib"
    metadata_path = tmp_path / "metadata.json"

    # run training on the small sample
    _ = t.preprocess_and_train(small, model_path, metadata_path, random_state=0)

    # artifacts should exist
    assert model_path.exists()
    assert metadata_path.exists()

    md = json.loads(metadata_path.read_text())
    assert "metrics" in md
    assert "accuracy" in md["metrics"]
