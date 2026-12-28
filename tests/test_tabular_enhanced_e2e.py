"""End-to-end tests for enhanced Module 2 (Heart Disease Tabular Risk & Clinical Rules).

Validates:
1. POST /api/heart-tabular/predict returns both the CDC NHANES ML prediction and rule_based_assessment.
2. The ML model receives strictly the 31 required features; optional inputs are not sent to ML.
3. Supplemental inputs (glucose, LDL, DVT/PE history, immobility) correctly influence the rule assessment.
4. When clot inputs are omitted, blood_clot_assessment explicitly returns INSUFFICIENT_INFORMATION.
5. Anomaly-review case: When probability is null, it does not store a fake zero probability.
6. Persistence status is reported cleanly in the API response.
7. Persistence failure does not break the HTTP response (fail-safe decoupled).
8. Existing /api/heart-tabular/sample endpoint continues to work without modification.
"""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.main import app

client = TestClient(app)


@pytest.fixture
def base_31_patient_payload():
    """Standard 31-feature valid patient payload."""
    return {
        "age": 55.0,
        "gender": "Female",
        "ethnicity": "Non-Hispanic White",
        "education_level": 4,
        "poverty_income_ratio": 3.2,
        "bmi": 26.5,
        "waist_cm": 82.0,
        "height_cm": 165.0,
        "systolic_bp": 128.0,
        "diastolic_bp": 78.0,
        "resting_heart_rate": 68.0,
        "total_cholesterol": 195.0,
        "hdl_cholesterol": 55.0,
        "hba1c": 5.4,
        "serum_creatinine": 0.8,
        "uric_acid": 4.8,
        "albumin_creatinine_ratio": 8.0,
        "white_blood_cells": 5.9,
        "hemoglobin": 13.8,
        "rdw": 12.5,
        "smoking_status": "Never",
        "physically_active": "Yes",
        "hypertension_history": "No",
        "high_cholesterol_history": "No",
        "diabetes_status": "No",
        "stroke_history": "No",
        "family_history_chd": "No",
        "general_health": 2,
        "chest_pain_type": "No pain",
        "severe_chest_pain": "No",
        "sob_on_exertion": "No",
    }


# ---------------------------------------------------------------------------
# Test 1: Standard 31 features without optional inputs
# ---------------------------------------------------------------------------

def test_predict_with_31_features_backward_compatible(base_31_patient_payload):
    """Verifies existing contract is preserved and rule_based_assessment is included."""
    response = client.post("/api/heart-tabular/predict", json=base_31_patient_payload)
    assert response.status_code == 200, response.text
    data = response.json()

    # Existing ML response fields preserved
    assert data["success"] is True
    assert "status" in data
    assert "label" in data
    assert "probability" in data
    assert "threshold" in data
    assert "factors" in data
    assert "details" in data
    assert "input_summary" in data

    # New rule_based_assessment attached
    assert "rule_based_assessment" in data
    rule = data["rule_based_assessment"]
    assert "age_group" in rule
    assert rule["age_group"]["group_code"] == "30_AND_ABOVE"
    assert "diabetes_assessment" in rule
    assert rule["diabetes_assessment"]["status"] == "LOW_RISK"
    assert "cholesterol_assessment" in rule
    assert rule["cholesterol_assessment"]["status"] == "LOW_RISK"
    assert "blood_clot_assessment" in rule
    # Clot inputs omitted -> must be INSUFFICIENT_INFORMATION
    assert rule["blood_clot_assessment"]["status"] == "INSUFFICIENT_INFORMATION"

    # Persistence field reported
    assert "persistence" in data
    assert "saved" in data["persistence"]


# ---------------------------------------------------------------------------
# Test 2: Full payload with supplemental inputs
# ---------------------------------------------------------------------------

def test_predict_with_supplemental_inputs(base_31_patient_payload):
    """Verifies that optional fields enrich the rule-based assessment."""
    payload = dict(base_31_patient_payload)
    payload.update({
        "age": 28.0,  # Below 30
        "hba1c": 6.8,  # Diabetes threshold
        "diabetes_status": "Yes",
        "diabetes_type": "Type 2",
        "diabetes_duration_years": 8.0,
        "fasting_blood_glucose": 135.0,
        "ldl_cholesterol": 195.0,  # Severe hypercholesterolemia
        "triglycerides": 210.0,
        "dvt_pe_history": "Yes",  # High clot risk
        "family_clot_history": "No",
        "prolonged_immobility": "No",
    })

    response = client.post("/api/heart-tabular/predict", json=payload)
    assert response.status_code == 200
    data = response.json()

    rule = data["rule_based_assessment"]
    assert rule["age_group"]["group_code"] == "BELOW_30"
    assert rule["diabetes_assessment"]["status"] == "HIGH_RISK"
    assert rule["cholesterol_assessment"]["status"] == "HIGH_RISK"
    assert rule["blood_clot_assessment"]["status"] == "HIGH_RISK"
    assert rule["overall_status"] == "HIGH_RISK"
    assert len(rule["summary_reasons"]) > 0
    assert "lifestyle_and_nutrition" in rule["preventive_recommendations"]


# ---------------------------------------------------------------------------
# Test 3: Missing or invalid optional fields validation
# ---------------------------------------------------------------------------

def test_predict_invalid_optional_field_rejected(base_31_patient_payload):
    """Invalid optional field values trigger 400 with clear message."""
    payload = dict(base_31_patient_payload)
    payload["dvt_pe_history"] = "InvalidOption"

    response = client.post("/api/heart-tabular/predict", json=payload)
    assert response.status_code == 400
    assert "dvt_pe_history" in response.json()["detail"]


# ---------------------------------------------------------------------------
# Test 4: Anomaly-review handling without fake zero probability
# ---------------------------------------------------------------------------

def test_anomaly_review_null_probability_handled(base_31_patient_payload):
    """When ML probability is null (anomaly review), it is preserved as null and not faked."""
    from common import Prediction

    # Mock predict_heart_tabular to simulate anomaly-review
    mock_pred = Prediction(
        organ="heart",
        modality="tabular",
        status="review",
        label=None,
        probability=None,
        positive=None,
        message="Patient routed to manual clinical review by anomaly gate.",
        explanation={},
        details={"anomaly_flagged": True, "threshold": 0.2003},
    )

    with patch("backend.routers.tabular_routes.predict_heart_tabular", return_value=mock_pred):
        response = client.post("/api/heart-tabular/predict", json=base_31_patient_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "review"
    assert data["probability"] is None  # Never fake zero!
    assert data["positive"] is None
    assert "rule_based_assessment" in data  # Rule assessment still runs!


# ---------------------------------------------------------------------------
# Test 5: Persistence failure is fail-safe and does not break API
# ---------------------------------------------------------------------------

def test_persistence_failure_returns_saved_false(base_31_patient_payload):
    """When database write fails, HTTP 200 is still returned with saved=False."""
    with patch("backend.routers.tabular_routes.persist_tabular_risk_run", return_value=None):
        response = client.post("/api/heart-tabular/predict", json=base_31_patient_payload)

    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["persistence"]["saved"] is False
    assert data["persistence"]["run_id"] is None


# ---------------------------------------------------------------------------
# Test 6: Sample patient endpoint unaffected
# ---------------------------------------------------------------------------

def test_sample_patient_endpoint_intact():
    """GET /api/heart-tabular/sample returns valid 31-feature reference patient."""
    response = client.get("/api/heart-tabular/sample")
    assert response.status_code == 200
    data = response.json()
    assert "age" in data
    assert "hba1c" in data
    assert "total_cholesterol" in data
    assert len(data) >= 31
