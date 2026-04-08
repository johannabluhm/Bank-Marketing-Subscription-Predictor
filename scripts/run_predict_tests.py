#!/usr/bin/env python3
"""Run a battery of prediction requests against the local FastAPI server.

Uses only the Python standard library so it works without extra packages.
"""

import json
import urllib.request
import urllib.error

URL = "http://127.0.0.1:8000/predict"

cases = [
    (
        "valid_single",
        {
            "records": [
                {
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
            ]
        },
    ),
    (
        "valid_multi",
        {
            "records": [
                {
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
                },
                {
                    "age": 30,
                    "job": "technician",
                    "marital": "single",
                    "education": "tertiary",
                    "default": "no",
                    "balance": 500,
                    "housing": "yes",
                    "loan": "no",
                    "contact": "telephone",
                    "day": 10,
                    "month": "jun",
                    "duration": 120,
                    "campaign": 2,
                    "pdays": -1,
                    "previous": 0,
                    "poutcome": "unknown",
                },
            ]
        },
    ),
    (
        "unknown_field_in_record",
        {
            "records": [
                {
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
                    "extra_field": "bad",
                }
            ]
        },
    ),
    (
        "missing_required_field",
        {
            "records": [
                {
                    # missing 'age'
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
            ]
        },
    ),
    (
        "out_of_range_age",
        {
            "records": [
                {
                    "age": 10,
                    "job": "admin.",
                    "marital": "married",
                    "education": "secondary",
                    "default": "no",
                    "balance": 100,
                    "housing": "no",
                    "loan": "no",
                    "contact": "cellular",
                    "day": 5,
                    "month": "may",
                    "duration": 100,
                    "campaign": 1,
                    "pdays": -1,
                    "previous": 0,
                    "poutcome": "unknown",
                }
            ]
        },
    ),
    (
        "invalid_categorical_value",
        {
            "records": [
                {
                    "age": 41,
                    "job": "invalid_job",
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
            ]
        },
    ),
]


def do_post(payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        URL, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            b = resp.read()
            try:
                return resp.status, json.loads(b)
            except Exception:
                return resp.status, b.decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            err = json.loads(body)
        except Exception:
            err = body.decode("utf-8", errors="replace")
        return e.code, err
    except Exception as e:
        return None, str(e)


if __name__ == "__main__":
    for name, payload in cases:
        print("===", name, "===")
        status, body = do_post(payload)
        print("Status:", status)
        print(json.dumps(body, indent=2, ensure_ascii=False))
        print()

    # health and info
    print("=== health ===")
    try:
        import urllib.request as ureq

        with ureq.urlopen("http://127.0.0.1:8000/health") as r:
            print(r.status, r.read().decode())
    except Exception as e:
        print("health error:", e)

    print("=== info ===")
    try:
        import urllib.request as ureq

        with ureq.urlopen("http://127.0.0.1:8000/info") as r:
            print(r.status, r.read().decode())
    except Exception as e:
        print("info error:", e)
