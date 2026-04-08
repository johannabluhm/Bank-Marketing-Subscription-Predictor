import pytest

from bank_marketing_pro.app.schemas import BankMarketingRecord
from pydantic import ValidationError


def sample_record():
    return {
        "age": 30,
        "job": "admin.",
        "marital": "single",
        "education": "secondary",
        "default": "no",
        "balance": 100,
        "housing": "yes",
        "loan": "no",
        "contact": "cellular",
        "day": 15,
        "month": "may",
        "duration": 100,
        "campaign": 1,
        "pdays": -1,
        "previous": 0,
        "poutcome": "unknown",
    }


def test_valid_record_passes():
    rec = sample_record()
    obj = BankMarketingRecord.model_validate(rec)
    assert obj.age == 30
    assert obj.job == "admin."


def test_invalid_age_rejected():
    rec = sample_record()
    rec["age"] = 10
    with pytest.raises(ValidationError):
        BankMarketingRecord.model_validate(rec)


def test_invalid_category_rejected():
    rec = sample_record()
    rec["job"] = "invalid-job"
    with pytest.raises(ValidationError):
        BankMarketingRecord.model_validate(rec)


def test_unknown_field_rejected():
    rec = sample_record()
    rec["unexpected_field"] = "bad"
    with pytest.raises(ValidationError):
        BankMarketingRecord.model_validate(rec)
