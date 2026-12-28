"""Unit tests for the evidence-based cardiovascular clinical rules module.

Tests:
1. Age boundaries (29 vs 30 years).
2. Missing and invalid inputs produce explicit INSUFFICIENT_INFORMATION.
3. Diabetes assessment per ADA 2024 criteria (normal, prediabetes, diabetes).
4. Cholesterol assessment per 2018 AHA/ACC criteria (desirable, borderline, severe).
5. Blood clot assessment per CHEST/Caprini criteria (insufficient, low, moderate, high).
6. Overall synthesized assessment logic.
7. Verification that no automatic medication prescriptions are emitted.
8. Clinical guidelines and disclaimer presence.
"""
from __future__ import annotations

import sys
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.clinical_rules.cardiovascular_risk_rules import (
    evaluate_age_group,
    evaluate_diabetes_risk,
    evaluate_cholesterol_risk,
    evaluate_blood_clot_risk,
    evaluate_cardiovascular_rules,
    RULESET_VERSION,
    GUIDELINE_SOURCES,
    DISCLAIMER_TEXT,
)


# ---------------------------------------------------------------------------
# 1. Age Group Stratification Tests
# ---------------------------------------------------------------------------

class TestAgeStratification:
    def test_age_29_classified_as_below_30(self):
        result = evaluate_age_group(29.0)
        assert result.group_code == "BELOW_30"
        assert "Young Adult" in result.label
        assert "lifetime" in result.clinical_context.lower()

    def test_age_30_classified_as_30_and_above(self):
        result = evaluate_age_group(30.0)
        assert result.group_code == "30_AND_ABOVE"
        assert "30+" in result.label
        assert "surveillance" in result.clinical_context.lower()

    def test_age_18_boundary(self):
        result = evaluate_age_group(18.0)
        assert result.group_code == "BELOW_30"

    def test_age_65_senior(self):
        result = evaluate_age_group(65.0)
        assert result.group_code == "30_AND_ABOVE"

    def test_age_none_handled_gracefully(self):
        result = evaluate_age_group(None)
        assert result.group_code == "UNKNOWN"
        assert result.age_years is None


# ---------------------------------------------------------------------------
# 2. Missing Inputs & Insufficient Information Tests
# ---------------------------------------------------------------------------

class TestMissingAndInvalidInputs:
    def test_empty_inputs_returns_insufficient_information(self):
        res = evaluate_cardiovascular_rules({})
        assert res["diabetes_assessment"]["status"] == "INSUFFICIENT_INFORMATION"
        assert res["cholesterol_assessment"]["status"] == "INSUFFICIENT_INFORMATION"
        assert res["blood_clot_assessment"]["status"] == "INSUFFICIENT_INFORMATION"
        assert res["overall_status"] == "INSUFFICIENT_INFORMATION"

    def test_blood_clot_returns_insufficient_if_all_three_clot_fields_missing(self):
        # Even with full metabolic features, omitting clot fields MUST NOT assume low clot risk
        inputs = {
            "age": 45.0,
            "hba1c": 5.2,
            "diabetes_status": "No",
            "total_cholesterol": 180.0,
            "hdl_cholesterol": 55.0,
            "high_cholesterol_history": "No",
        }
        res = evaluate_cardiovascular_rules(inputs)
        assert res["diabetes_assessment"]["status"] == "LOW_RISK"
        assert res["cholesterol_assessment"]["status"] == "LOW_RISK"
        assert res["blood_clot_assessment"]["status"] == "INSUFFICIENT_INFORMATION"
        assert "Clot History Not Assessed" in res["blood_clot_assessment"]["label"]

    def test_invalid_types_handled_gracefully(self):
        inputs = {
            "age": "invalid_age",
            "hba1c": "not_a_number",
            "total_cholesterol": None,
            "dvt_pe_history": "UnknownValue",
        }
        res = evaluate_cardiovascular_rules(inputs)
        assert res["age_group"]["group_code"] == "UNKNOWN"
        assert res["diabetes_assessment"]["status"] == "INSUFFICIENT_INFORMATION"
        assert res["cholesterol_assessment"]["status"] == "INSUFFICIENT_INFORMATION"
        assert res["blood_clot_assessment"]["status"] == "INSUFFICIENT_INFORMATION"


# ---------------------------------------------------------------------------
# 3. Diabetes Category Tests (ADA 2024 Criteria)
# ---------------------------------------------------------------------------

class TestDiabetesAssessment:
    def test_normal_glycemic_profile(self):
        inputs = {"hba1c": 5.2, "diabetes_status": "No", "fasting_blood_glucose": 88.0}
        res = evaluate_diabetes_risk(inputs)
        assert res.status == "LOW_RISK"
        assert res.severity == "LOW"
        assert any("< 5.7%" in r for r in res.reasons)

    def test_prediabetes_by_hba1c(self):
        inputs = {"hba1c": 5.9, "diabetes_status": "No"}
        res = evaluate_diabetes_risk(inputs)
        assert res.status == "MODERATE_RISK"
        assert res.severity == "MODERATE"
        assert "Prediabetes" in res.label
        assert any("5.7%–6.4%" in r for r in res.reasons)

    def test_prediabetes_by_fasting_glucose(self):
        inputs = {"hba1c": 5.4, "diabetes_status": "No", "fasting_blood_glucose": 112.0}
        res = evaluate_diabetes_risk(inputs)
        assert res.status == "MODERATE_RISK"
        assert any("impaired fasting glucose" in r.lower() for r in res.reasons)

    def test_diabetes_by_hba1c_threshold(self):
        inputs = {"hba1c": 6.8, "diabetes_status": "No"}
        res = evaluate_diabetes_risk(inputs)
        assert res.status == "HIGH_RISK"
        assert res.severity == "HIGH"
        assert any(">= 6.5%" in r for r in res.reasons)

    def test_diabetes_by_diagnosed_status(self):
        inputs = {
            "hba1c": 7.5,
            "diabetes_status": "Yes",
            "diabetes_duration_years": 12.0,
            "diabetes_type": "Type 2",
        }
        res = evaluate_diabetes_risk(inputs)
        assert res.status == "HIGH_RISK"
        assert any("history of diabetes" in r.lower() for r in res.reasons)
        assert any("12 years" in r for r in res.reasons)


# ---------------------------------------------------------------------------
# 4. Cholesterol Category Tests (2018 AHA/ACC Criteria)
# ---------------------------------------------------------------------------

class TestCholesterolAssessment:
    def test_desirable_lipid_profile(self):
        inputs = {
            "total_cholesterol": 175.0,
            "hdl_cholesterol": 58.0,
            "high_cholesterol_history": "No",
            "ldl_cholesterol": 95.0,
            "triglycerides": 110.0,
            "gender": "Female",
        }
        res = evaluate_cholesterol_risk(inputs)
        assert res.status == "LOW_RISK"
        assert res.severity == "LOW"
        assert "Desirable" in res.label

    def test_borderline_total_cholesterol(self):
        inputs = {
            "total_cholesterol": 215.0,
            "hdl_cholesterol": 50.0,
            "high_cholesterol_history": "No",
        }
        res = evaluate_cholesterol_risk(inputs)
        assert res.status == "MODERATE_RISK"
        assert any("Borderline-high" in r for r in res.reasons)

    def test_low_hdl_in_female(self):
        inputs = {
            "total_cholesterol": 180.0,
            "hdl_cholesterol": 42.0,  # Below 50 mg/dL for women
            "high_cholesterol_history": "No",
            "gender": "Female",
        }
        res = evaluate_cholesterol_risk(inputs)
        assert res.status == "MODERATE_RISK"
        assert any("Low HDL-C" in r for r in res.reasons)

    def test_severe_hypercholesterolemia_ldl_190(self):
        inputs = {
            "total_cholesterol": 260.0,
            "hdl_cholesterol": 45.0,
            "ldl_cholesterol": 195.0,
            "high_cholesterol_history": "Yes",
        }
        res = evaluate_cholesterol_risk(inputs)
        assert res.status == "HIGH_RISK"
        assert res.severity == "HIGH"
        assert any(">= 190 mg/dL" in r for r in res.reasons)

    def test_severe_hypertriglyceridemia_500(self):
        inputs = {
            "total_cholesterol": 190.0,
            "hdl_cholesterol": 40.0,
            "triglycerides": 550.0,
            "high_cholesterol_history": "No",
        }
        res = evaluate_cholesterol_risk(inputs)
        assert res.status == "HIGH_RISK"
        assert any(">= 500 mg/dL" in r for r in res.reasons)


# ---------------------------------------------------------------------------
# 5. Blood Clot Category Tests (CHEST / Caprini Criteria)
# ---------------------------------------------------------------------------

class TestBloodClotAssessment:
    def test_all_negative_clot_inputs_produces_low_risk(self):
        inputs = {
            "dvt_pe_history": "No",
            "family_clot_history": "No",
            "prolonged_immobility": "No",
            "age": 28.0,
            "bmi": 22.0,
            "smoking_status": "Never",
        }
        res = evaluate_blood_clot_risk(inputs)
        assert res.status == "LOW_RISK"
        assert res.severity == "LOW"

    def test_personal_dvt_pe_history_is_high_risk(self):
        inputs = {
            "dvt_pe_history": "Yes",
            "family_clot_history": "No",
            "prolonged_immobility": "No",
        }
        res = evaluate_blood_clot_risk(inputs)
        assert res.status == "HIGH_RISK"
        assert res.severity == "HIGH"
        assert any("deep vein thrombosis" in r.lower() for r in res.reasons)

    def test_prolonged_immobility_alone_is_moderate_risk(self):
        inputs = {
            "dvt_pe_history": "No",
            "family_clot_history": "No",
            "prolonged_immobility": "Yes",
        }
        res = evaluate_blood_clot_risk(inputs)
        assert res.status == "MODERATE_RISK"
        assert any("immobility" in r.lower() for r in res.reasons)

    def test_immobility_compounded_with_family_history_is_high_risk(self):
        inputs = {
            "dvt_pe_history": "No",
            "family_clot_history": "Yes",
            "prolonged_immobility": "Yes",
        }
        res = evaluate_blood_clot_risk(inputs)
        assert res.status == "HIGH_RISK"
        assert any("compounded" in r.lower() for r in res.reasons)

    def test_family_history_alone_is_moderate_risk(self):
        inputs = {
            "dvt_pe_history": "No",
            "family_clot_history": "Yes",
            "prolonged_immobility": "No",
        }
        res = evaluate_blood_clot_risk(inputs)
        assert res.status == "MODERATE_RISK"
        assert any("family history" in r.lower() for r in res.reasons)


# ---------------------------------------------------------------------------
# 6. Overall Synthesis & Guideline Compliance Tests
# ---------------------------------------------------------------------------

class TestOverallSynthesisAndSafety:
    def test_full_patient_profile_synthesis(self):
        inputs = {
            "age": 52.0,
            "gender": "Male",
            "hba1c": 7.1,
            "diabetes_status": "Yes",
            "total_cholesterol": 245.0,
            "hdl_cholesterol": 38.0,
            "high_cholesterol_history": "Yes",
            "dvt_pe_history": "No",
            "family_clot_history": "No",
            "prolonged_immobility": "No",
        }
        res = evaluate_cardiovascular_rules(inputs)

        assert res["age_group"]["group_code"] == "30_AND_ABOVE"
        assert res["diabetes_assessment"]["status"] == "HIGH_RISK"
        assert res["cholesterol_assessment"]["status"] == "HIGH_RISK"
        assert res["blood_clot_assessment"]["status"] == "LOW_RISK"
        assert res["overall_status"] == "HIGH_RISK"
        assert res["overall_severity"] == "HIGH"
        assert len(res["summary_reasons"]) > 0
        assert "glycemic_health" in res["preventive_recommendations"]
        assert "lipid_management" in res["preventive_recommendations"]
        assert "thromboembolic_and_mobility" in res["preventive_recommendations"]

    def test_metadata_contains_guideline_sources(self):
        res = evaluate_cardiovascular_rules({"age": 25.0})
        meta = res["metadata"]
        assert meta["ruleset_version"] == RULESET_VERSION
        assert "diabetes_guideline" in meta["guideline_sources"]
        assert "cholesterol_guideline" in meta["guideline_sources"]
        assert "thrombosis_guideline" in meta["guideline_sources"]

    def test_disclaimer_present_in_output(self):
        res = evaluate_cardiovascular_rules({"age": 45.0})
        assert "disclaimer" in res
        assert "NOT as a diagnostic verdict" in res["disclaimer"]
        assert "licensed physician" in res["disclaimer"]

    def test_no_medication_prescriptions_in_recommendations(self):
        inputs = {
            "age": 62.0,
            "diabetes_status": "Yes",
            "hba1c": 8.5,
            "total_cholesterol": 290.0,
            "ldl_cholesterol": 210.0,
            "dvt_pe_history": "Yes",
            "prolonged_immobility": "Yes",
        }
        res = evaluate_cardiovascular_rules(inputs)
        # Flatten all recommendations
        all_recs = []
        for cat_recs in res["preventive_recommendations"].values():
            all_recs.extend(cat_recs)
        all_text = " ".join(all_recs).lower()

        # Ensure no automatic prescription of drugs
        prohibited_phrases = [
            "take aspirin", "start aspirin", "prescribe aspirin",
            "start statin", "take statin", "prescribe statin",
            "take warfarin", "start heparin", "prescribe anticoagulant",
            "take anticoagulant",
        ]
        for phrase in prohibited_phrases:
            assert phrase not in all_text, f"Forbidden automatic prescription phrase found: {phrase}"

