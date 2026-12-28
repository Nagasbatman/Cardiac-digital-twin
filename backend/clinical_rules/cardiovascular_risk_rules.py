"""Evidence-based clinical rules module for cardiovascular risk assessment.

Provides rule-guided cardiometabolic and thromboembolic evaluations alongside
the independent CDC NHANES machine learning model:
1. Age stratification (< 30 vs >= 30) per ACC/AHA Primary Prevention Guidelines.
2. Diabetes-related evaluation per ADA Standards of Care in Diabetes (2024).
3. Cholesterol-related evaluation per 2018 AHA/ACC Cholesterol Guidelines.
4. Blood-clot-related risk factor evaluation per CHEST Guidelines & Caprini criteria.
5. Overall synthesized rule-based assessment with category-specific preventive guidance.

IMPORTANT CLINICAL CONSTRAINTS:
- Non-diagnostic screening and educational prototype only.
- Does NOT diagnose or predict actual heart attacks, cardiac arrests, or acute thromboembolisms.
- Missing required clinical inputs produce an explicit "INSUFFICIENT_INFORMATION" status.
- Does NOT automatically prescribe or recommend aspirin, anticoagulants, or medications.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


RULESET_VERSION = "1.0.0"

GUIDELINE_SOURCES = {
    "age_stratification": (
        "2019 ACC/AHA Guideline on the Primary Prevention of Cardiovascular Disease "
        "(Arnett DK, et al. Circulation. 2019;140:e596-e646). "
        "Age < 30 focuses on lifetime risk reduction, healthy lifestyle habits, and "
        "early screening for monogenic dyslipidemia and early-onset metabolic disease."
    ),
    "diabetes_guideline": (
        "American Diabetes Association (ADA) Standards of Care in Diabetes—2024. "
        "Classification and Diagnosis of Diabetes: Diabetes Care 2024;47(Suppl. 1):S20–S42; "
        "Cardiovascular Disease and Risk Management: Diabetes Care 2024;47(Suppl. 1):S179–S218. "
        "Normal: HbA1c < 5.7% (FBG < 100 mg/dL); Prediabetes: HbA1c 5.7–6.4% (FBG 100–125 mg/dL); "
        "Diabetes: HbA1c >= 6.5% (FBG >= 126 mg/dL)."
    ),
    "cholesterol_guideline": (
        "2018 AHA/ACC/AACVPR/AAPA/ABC/ACPM/ADA/AGS/APhA/ASPC/NLA/PCNA Guideline on the "
        "Management of Blood Cholesterol (Grundy SM, et al. Circulation. 2019;139:e1082–e1143). "
        "Desirable: Total Cholesterol < 200 mg/dL, HDL >= 40 mg/dL (men) / >= 50 mg/dL (women), "
        "LDL < 100 mg/dL, Triglycerides < 150 mg/dL; Severe Hypercholesterolemia: LDL >= 190 mg/dL or TC >= 240 mg/dL."
    ),
    "thrombosis_guideline": (
        "American College of Chest Physicians (CHEST) Antithrombotic Therapy for VTE Disease (2016/2021 Update) "
        "and Caprini Risk Assessment Model for Venous Thromboembolism (Caprini JA. Dis Mon. 2005;51:70–78). "
        "Personal VTE history (DVT/PE) is a major persistent risk factor. Family history and prolonged "
        "immobility provoke heightened venous stasis risk. Non-pharmacological prophylaxis highlighted."
    ),
}

DISCLAIMER_TEXT = (
    "This rule-based evaluation is an evidence-based clinical screening tool based on published professional "
    "guidelines (ADA 2024, ACC/AHA 2018/2019, CHEST 2021). It is intended strictly for risk stratification and "
    "preventive education, NOT as a diagnostic verdict, and does NOT predict the occurrence of an acute heart attack, "
    "cardiac arrest, or blood clot. Clinical decisions, diagnostic workups, and pharmacological treatments must be "
    "directed by a licensed physician."
)


@dataclass
class AgeGroupAssessment:
    group_code: str  # "BELOW_30" or "30_AND_ABOVE"
    age_years: Optional[float]
    label: str
    clinical_context: str
    guideline_source: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CategoryAssessment:
    category: str
    status: str  # "LOW_RISK", "MODERATE_RISK", "HIGH_RISK", "INSUFFICIENT_INFORMATION"
    label: str
    severity: str  # "LOW", "MODERATE", "HIGH", "INSUFFICIENT"
    reasons: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    guideline_source: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class RuleEvaluationResult:
    age_group: AgeGroupAssessment
    diabetes_assessment: CategoryAssessment
    cholesterol_assessment: CategoryAssessment
    blood_clot_assessment: CategoryAssessment
    overall_status: str
    overall_label: str
    overall_severity: str
    summary_reasons: List[str]
    preventive_recommendations: Dict[str, List[str]]
    metadata: Dict[str, Any]
    disclaimer: str = DISCLAIMER_TEXT

    def to_dict(self) -> Dict[str, Any]:
        return {
            "age_group": self.age_group.to_dict(),
            "diabetes_assessment": self.diabetes_assessment.to_dict(),
            "cholesterol_assessment": self.cholesterol_assessment.to_dict(),
            "blood_clot_assessment": self.blood_clot_assessment.to_dict(),
            "overall_status": self.overall_status,
            "overall_label": self.overall_label,
            "overall_severity": self.overall_severity,
            "summary_reasons": self.summary_reasons,
            "preventive_recommendations": self.preventive_recommendations,
            "metadata": self.metadata,
            "disclaimer": self.disclaimer,
        }


def _clean_str(val: Any) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip()
    return s if s else None


def _clean_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


# ---------------------------------------------------------------------------
# 1. Age Stratification
# ---------------------------------------------------------------------------

def evaluate_age_group(age: Optional[float]) -> AgeGroupAssessment:
    """Classifies age into below 30 (18–29) vs 30 and above per ACC/AHA guidance."""
    src = GUIDELINE_SOURCES["age_stratification"]
    if age is None:
        return AgeGroupAssessment(
            group_code="UNKNOWN",
            age_years=None,
            label="Age Unspecified",
            clinical_context="Age is required to contextualize cardiometabolic and atherosclerotic risk horizons.",
            guideline_source=src,
        )

    if age < 30.0:
        return AgeGroupAssessment(
            group_code="BELOW_30",
            age_years=age,
            label="Young Adult (18–29 years)",
            clinical_context=(
                "Per 2019 ACC/AHA Primary Prevention Guidelines, short-term 10-year hard ASCVD risk is low in "
                "young adults under 30. Clinical emphasis is placed on lifetime cardiovascular risk reduction, "
                "establishing enduring healthy dietary and exercise patterns, and identifying early-onset "
                "familial lipid or glycemic disorders."
            ),
            guideline_source=src,
        )
    else:
        return AgeGroupAssessment(
            group_code="30_AND_ABOVE",
            age_years=age,
            label="Adult (30+ years)",
            clinical_context=(
                "Cumulative vascular exposure to cardiometabolic and lipid risk factors increases with advancing "
                "age. Standard 10-year and lifetime ASCVD risk evaluation intervals and established clinical "
                "surveillance thresholds apply (2018 AHA/ACC, 2019 ACC/AHA Guidelines)."
            ),
            guideline_source=src,
        )


# ---------------------------------------------------------------------------
# 2. Diabetes-Related Assessment
# ---------------------------------------------------------------------------

def evaluate_diabetes_risk(inputs: Dict[str, Any]) -> CategoryAssessment:
    """Evaluates diabetes and glycemic risk per ADA Standards of Care in Diabetes (2024).

    Inputs considered:
    - hba1c (float, %): core diagnostic metric
    - diabetes_status (str, 'Yes'/'No'): reported history
    - fasting_blood_glucose (optional float, mg/dL)
    - diabetes_duration_years (optional float)
    - diabetes_type (optional str)
    """
    src = GUIDELINE_SOURCES["diabetes_guideline"]
    hba1c = _clean_float(inputs.get("hba1c"))
    status_str = _clean_str(inputs.get("diabetes_status"))
    fbg = _clean_float(inputs.get("fasting_blood_glucose"))
    duration = _clean_float(inputs.get("diabetes_duration_years"))
    d_type = _clean_str(inputs.get("diabetes_type"))

    # Missing core info check
    if hba1c is None and (status_str is None or status_str not in {"Yes", "No"}):
        return CategoryAssessment(
            category="diabetes",
            status="INSUFFICIENT_INFORMATION",
            label="Insufficient Information",
            severity="INSUFFICIENT",
            reasons=["Glycemic status cannot be evaluated because neither HbA1c nor diagnosed diabetes status was provided."],
            recommendations=[
                "Obtain a laboratory HbA1c test or fasting plasma glucose measurement to evaluate glycemic status.",
                "Consult a healthcare professional for standard baseline glycemic screening.",
            ],
            guideline_source=src,
        )

    reasons: List[str] = []
    recommendations: List[str] = []

    # High Risk / Diabetes Pattern criteria
    is_high = False
    if status_str == "Yes":
        is_high = True
        reasons.append("Established clinical history of diabetes mellitus.")
    if hba1c is not None and hba1c >= 6.5:
        is_high = True
        reasons.append(f"Measured HbA1c of {hba1c:.1f}% meets the ADA diagnostic threshold for diabetes (>= 6.5%).")
    if fbg is not None and fbg >= 126.0:
        is_high = True
        reasons.append(f"Fasting blood glucose of {fbg:.0f} mg/dL meets the ADA threshold for diabetes (>= 126 mg/dL).")

    if is_high:
        if hba1c is not None and hba1c >= 8.0:
            reasons.append(f"HbA1c of {hba1c:.1f}% indicates substantially elevated glycemic levels (>= 8.0%), warranting clinical glycemic optimization.")
        if duration is not None and duration >= 10.0:
            reasons.append(f"Long diabetes duration ({duration:.0f} years) significantly enhances microvascular and cardiovascular risk.")
        if d_type:
            reasons.append(f"Reported diabetes classification: {d_type}.")

        recommendations.extend([
            "Schedule regular glycemic monitoring with HbA1c testing every 3 to 6 months per ADA recommendations.",
            "Undergo comprehensive annual cardiovascular risk and microvascular screening (renal function, lipid profile, retinopathy, neuropathy).",
            "Engage in diabetes self-management education and medical nutrition therapy focusing on consistent, high-fiber carbohydrate distribution.",
            "Aim for at least 150 minutes per week of moderate-to-vigorous aerobic exercise combined with 2–3 weekly resistance training sessions (per ADA guidelines).",
        ])
        return CategoryAssessment(
            category="diabetes",
            status="HIGH_RISK",
            label="High Glycemic Risk / Established Diabetes Pattern",
            severity="HIGH",
            reasons=reasons,
            recommendations=recommendations,
            guideline_source=src,
        )

    # Moderate Risk / Prediabetes Pattern criteria
    is_moderate = False
    if hba1c is not None and 5.7 <= hba1c < 6.5:
        is_moderate = True
        reasons.append(f"HbA1c of {hba1c:.1f}% falls in the ADA prediabetes range (5.7%–6.4%).")
    if fbg is not None and 100.0 <= fbg < 126.0:
        is_moderate = True
        reasons.append(f"Fasting blood glucose of {fbg:.0f} mg/dL falls in the impaired fasting glucose range (100–125 mg/dL).")

    if is_moderate:
        recommendations.extend([
            "Implement structured lifestyle modifications targeting 5%–7% weight reduction if overweight (Diabetes Prevention Program model).",
            "Engage in at least 150 minutes per week of moderate-intensity physical activity (e.g., brisk walking).",
            "Adopt an eating pattern rich in whole grains, legumes, vegetables, and lean proteins while limiting refined sugars and sweetened beverages.",
            "Repeat glycemic testing (HbA1c or fasting plasma glucose) annually to monitor trajectory (per ADA 2024).",
        ])
        return CategoryAssessment(
            category="diabetes",
            status="MODERATE_RISK",
            label="Moderate Glycemic Risk / Prediabetes Pattern",
            severity="MODERATE",
            reasons=reasons,
            recommendations=recommendations,
            guideline_source=src,
        )

    # Low Risk / Normal Glycemic Profile criteria
    if hba1c is not None:
        reasons.append(f"HbA1c of {hba1c:.1f}% is within the normal glycemic reference range (< 5.7% per ADA 2024 criteria).")
    if fbg is not None and fbg < 100.0:
        reasons.append(f"Fasting blood glucose of {fbg:.0f} mg/dL is within the normal fasting range (< 100 mg/dL).")
    reasons.append("No reported personal history of diabetes.")

    recommendations.extend([
        "Maintain current heart-healthy nutritional and physical activity routines to preserve normal glycemic metabolism.",
        "Undergo routine screening for prediabetes and diabetes at minimum 3-year intervals starting at age 35, or sooner if risk factors change (ADA 2024).",
    ])
    return CategoryAssessment(
        category="diabetes",
        status="LOW_RISK",
        label="Low Glycemic Risk / Normal Glycemic Profile",
        severity="LOW",
        reasons=reasons,
        recommendations=recommendations,
        guideline_source=src,
    )


# ---------------------------------------------------------------------------
# 3. Cholesterol-Related Assessment
# ---------------------------------------------------------------------------

def evaluate_cholesterol_risk(inputs: Dict[str, Any]) -> CategoryAssessment:
    """Evaluates lipid and cholesterol risk per 2018 AHA/ACC Guidelines.

    Inputs considered:
    - total_cholesterol (float, mg/dL)
    - hdl_cholesterol (float, mg/dL)
    - high_cholesterol_history (str, 'Yes'/'No')
    - ldl_cholesterol (optional float, mg/dL)
    - triglycerides (optional float, mg/dL)
    - gender (optional str, 'Male'/'Female')
    """
    src = GUIDELINE_SOURCES["cholesterol_guideline"]
    tc = _clean_float(inputs.get("total_cholesterol"))
    hdl = _clean_float(inputs.get("hdl_cholesterol"))
    chol_hist = _clean_str(inputs.get("high_cholesterol_history"))
    ldl = _clean_float(inputs.get("ldl_cholesterol"))
    tg = _clean_float(inputs.get("triglycerides"))
    gender = _clean_str(inputs.get("gender"))

    # Missing core info check
    if tc is None and hdl is None and ldl is None and (chol_hist is None or chol_hist not in {"Yes", "No"}):
        return CategoryAssessment(
            category="cholesterol",
            status="INSUFFICIENT_INFORMATION",
            label="Insufficient Information",
            severity="INSUFFICIENT",
            reasons=["Lipid status cannot be evaluated because total cholesterol, HDL, and cholesterol history were not provided."],
            recommendations=[
                "Obtain a comprehensive fasting lipid panel (Total Cholesterol, HDL-C, LDL-C, Triglycerides).",
                "Review lipid parameters with a physician to establish baseline cardiovascular risk.",
            ],
            guideline_source=src,
        )

    reasons: List[str] = []
    recommendations: List[str] = []

    # High Risk / Severe Hyperlipidemia criteria
    is_high = False
    if ldl is not None and ldl >= 190.0:
        is_high = True
        reasons.append(f"Severe hypercholesterolemia: LDL-C of {ldl:.0f} mg/dL meets AHA/ACC high-risk criterion (>= 190 mg/dL).")
    if tc is not None and tc >= 240.0:
        is_high = True
        reasons.append(f"High total cholesterol: {tc:.0f} mg/dL meets the high-cholesterol threshold (>= 240 mg/dL).")
    if tg is not None and tg >= 500.0:
        is_high = True
        reasons.append(f"Severe hypertriglyceridemia: {tg:.0f} mg/dL (>= 500 mg/dL) increases metabolic and acute pancreatic risk.")

    if is_high:
        if chol_hist == "Yes":
            reasons.append("Reported prior clinical history of hypercholesterolemia.")
        recommendations.extend([
            "Consult a physician for clinical evaluation of severe lipid elevation and individualized cardiovascular risk assessment.",
            "Adopt a therapeutic dietary pattern: restrict saturated fat to < 6% of daily energy intake, minimize dietary trans fats, and increase soluble viscous fiber (10–25 g/day) per AHA/ACC guidance.",
            "Incorporate regular moderate-intensity aerobic exercise (minimum 150 minutes/week) and weight management.",
            "Re-evaluate fasting lipid panel in 4 to 12 weeks to assess response to lifestyle interventions.",
        ])
        return CategoryAssessment(
            category="cholesterol",
            status="HIGH_RISK",
            label="High Lipid Risk / Hyperlipidemia",
            severity="HIGH",
            reasons=reasons,
            recommendations=recommendations,
            guideline_source=src,
        )

    # Moderate Risk / Borderline Dyslipidemia criteria
    is_moderate = False
    if tc is not None and 200.0 <= tc < 240.0:
        is_moderate = True
        reasons.append(f"Borderline-high total cholesterol: {tc:.0f} mg/dL (desirable < 200 mg/dL).")
    if ldl is not None and 130.0 <= ldl < 190.0:
        is_moderate = True
        reasons.append(f"Elevated LDL-C: {ldl:.0f} mg/dL (optimal < 100 mg/dL, borderline 130–159 mg/dL, high 160–189 mg/dL).")
    if tg is not None and 150.0 <= tg < 500.0:
        is_moderate = True
        reasons.append(f"Elevated fasting triglycerides: {tg:.0f} mg/dL (normal < 150 mg/dL).")

    # Low HDL evaluation per gender (AHA/ACC: < 40 men, < 50 women)
    if hdl is not None:
        hdl_thresh = 50.0 if gender == "Female" else 40.0
        if hdl < hdl_thresh:
            is_moderate = True
            reasons.append(f"Low HDL-C ({hdl:.0f} mg/dL below the protective threshold of {hdl_thresh:.0f} mg/dL for {gender or 'adults'}).")

    if chol_hist == "Yes" and not is_moderate:
        is_moderate = True
        reasons.append("Reported clinical history of elevated cholesterol despite current lipid levels.")

    if is_moderate:
        recommendations.extend([
            "Emphasize a cardioprotective diet: Mediterranean or DASH-style eating pattern rich in fruits, vegetables, whole grains, nuts, and legumes.",
            "Limit intake of processed meats, refined starches, and sugar-sweetened beverages to improve lipid profile and triglyceride levels.",
            "Engage in regular physical activity (minimum 150 minutes/week of moderate-intensity aerobic exercise).",
            "Repeat fasting lipid profile within 12 months to evaluate trend and response to lifestyle modifications.",
        ])
        return CategoryAssessment(
            category="cholesterol",
            status="MODERATE_RISK",
            label="Moderate Lipid Risk / Borderline Dyslipidemia",
            severity="MODERATE",
            reasons=reasons,
            recommendations=recommendations,
            guideline_source=src,
        )

    # Low Risk / Optimal Lipid Profile
    if tc is not None:
        reasons.append(f"Total cholesterol of {tc:.0f} mg/dL is in the desirable range (< 200 mg/dL).")
    if hdl is not None:
        reasons.append(f"HDL-C of {hdl:.0f} mg/dL meets or exceeds recommended levels (>= 40 mg/dL men, >= 50 mg/dL women).")
    if ldl is not None and ldl < 130.0:
        reasons.append(f"LDL-C of {ldl:.0f} mg/dL is within acceptable limits (< 130 mg/dL).")
    if tg is not None and tg < 150.0:
        reasons.append(f"Triglycerides of {tg:.0f} mg/dL are within the normal fasting range (< 150 mg/dL).")
    reasons.append("No reported history of hypercholesterolemia.")

    recommendations.extend([
        "Maintain current balanced dietary pattern and regular physical activity to sustain optimal lipid parameters.",
        "Recheck lipid panel every 4 to 6 years in healthy adults, or as advised by your healthcare provider (2018 AHA/ACC).",
    ])
    return CategoryAssessment(
        category="cholesterol",
        status="LOW_RISK",
        label="Low Lipid Risk / Desirable Lipid Profile",
        severity="LOW",
        reasons=reasons,
        recommendations=recommendations,
        guideline_source=src,
    )


# ---------------------------------------------------------------------------
# 4. Blood-Clot-Related Assessment (Thromboembolic Risk Factors)
# ---------------------------------------------------------------------------

def evaluate_blood_clot_risk(inputs: Dict[str, Any]) -> CategoryAssessment:
    """Evaluates venous thromboembolic (VTE) and thrombotic risk factors per CHEST and Caprini guidelines.

    Inputs considered:
    - dvt_pe_history (optional str, 'Yes'/'No')
    - family_clot_history (optional str, 'Yes'/'No')
    - prolonged_immobility (optional str, 'Yes'/'No')
    - age (optional float)
    - bmi (optional float)
    - smoking_status (optional str)

    CRITICAL RULE:
    If all three clot-specific inputs (dvt_pe_history, family_clot_history, prolonged_immobility)
    are missing or None, the assessment MUST return INSUFFICIENT_INFORMATION rather than
    assuming a low-risk result.
    """
    src = GUIDELINE_SOURCES["thrombosis_guideline"]
    dvt_pe = _clean_str(inputs.get("dvt_pe_history"))
    fam_clot = _clean_str(inputs.get("family_clot_history"))
    immobile = _clean_str(inputs.get("prolonged_immobility"))

    # Contextual features from ML payload
    age = _clean_float(inputs.get("age"))
    bmi = _clean_float(inputs.get("bmi"))
    smoking = _clean_str(inputs.get("smoking_status"))

    # Check for missing clot-specific information
    has_clot_info = any(x is not None and x in {"Yes", "No"} for x in [dvt_pe, fam_clot, immobile])
    if not has_clot_info:
        return CategoryAssessment(
            category="blood_clot",
            status="INSUFFICIENT_INFORMATION",
            label="Insufficient Information (Clot History Not Assessed)",
            severity="INSUFFICIENT",
            reasons=[
                "Thromboembolic risk factors cannot be determined because personal DVT/PE history, "
                "family history of blood clots, and immobility status were not provided."
            ],
            recommendations=[
                "Provide information on personal or family history of deep vein thrombosis (DVT) or pulmonary embolism (PE) for complete evaluation.",
                "Discuss venous thromboembolism risk factors with your healthcare provider during routine visits.",
                "Practice active leg movement and regular hydration during long journeys or periods of sedentary activity.",
            ],
            guideline_source=src,
        )

    reasons: List[str] = []
    recommendations: List[str] = []

    # High Risk criteria
    is_high = False
    if dvt_pe == "Yes":
        is_high = True
        reasons.append("Prior personal history of deep vein thrombosis (DVT) or pulmonary embolism (PE) is a major established clinical risk factor for recurrent venous thromboembolism (Caprini score +3, CHEST Guidelines).")

    if immobile == "Yes":
        compounding = []
        if fam_clot == "Yes":
            compounding.append("family history of thrombosis")
        if age is not None and age >= 60.0:
            compounding.append(f"age {age:.0f} >= 60")
        if bmi is not None and bmi >= 35.0:
            compounding.append(f"severe obesity BMI {bmi:.1f}")

        if compounding:
            is_high = True
            reasons.append(f"Prolonged immobility compounded by additional high-risk factors ({', '.join(compounding)}) substantially heightens venous stasis and thrombotic risk.")

    if is_high:
        recommendations.extend([
            "Consult your physician regarding individualized venous thromboembolism risk assessment and medical history documentation.",
            "Inform healthcare teams of personal clot history prior to any planned surgical procedure, hospitalization, or immobilization.",
            "During prolonged travel (> 4 hours) or sedentary periods: stand and walk regularly, perform seated calf flexion exercises, and maintain adequate oral hydration.",
            "Avoid constricting clothing across the waist and lower extremities during extended periods of sitting.",
            "Seek immediate emergency medical evaluation if sudden unilateral leg swelling, calf pain/tenderness, unexplained shortness of breath, or pleuritic chest pain occurs.",
        ])
        return CategoryAssessment(
            category="blood_clot",
            status="HIGH_RISK",
            label="High Thromboembolic Risk Factor Profile",
            severity="HIGH",
            reasons=reasons,
            recommendations=recommendations,
            guideline_source=src,
        )

    # Moderate Risk criteria
    is_moderate = False
    if immobile == "Yes":
        is_moderate = True
        reasons.append("Recent or current prolonged immobility (bed rest, cast, extended travel) acts as an active provoking factor for venous stasis (Caprini score criteria).")
    if fam_clot == "Yes":
        is_moderate = True
        reasons.append("First-degree family history of venous thromboembolism suggests potential hereditary or shared susceptibility (Caprini score +1).")

    # If personal history is negative, but multiple strong systemic enhancers exist
    systemic_enhancers = []
    if age is not None and age >= 60.0:
        systemic_enhancers.append(f"age {age:.0f}")
    if bmi is not None and bmi >= 30.0:
        systemic_enhancers.append(f"obesity BMI {bmi:.1f}")
    if smoking == "Current":
        systemic_enhancers.append("active smoking")

    if len(systemic_enhancers) >= 2 and not is_moderate:
        is_moderate = True
        reasons.append(f"Absence of reported personal or family clot history, but multiple systemic vascular risk factors present ({', '.join(systemic_enhancers)}) contributing to vascular and thrombotic risk.")

    if is_moderate:
        recommendations.extend([
            "Maintain frequent physical movement: interrupt prolonged sitting every 60–90 minutes with walking or leg muscle contractions.",
            "Stay well-hydrated during air travel, long drives, or sedentary desk work to maintain normal blood viscosity.",
            "Discuss VTE preventive measures with your physician prior to surgery, major trauma, or long-distance flights (> 4 hours).",
            "Be vigilant for potential symptoms of deep vein thrombosis (asymmetric leg swelling, tenderness) or pulmonary embolism (sudden breathlessness).",
        ])
        return CategoryAssessment(
            category="blood_clot",
            status="MODERATE_RISK",
            label="Moderate Thromboembolic Risk Factor Profile",
            severity="MODERATE",
            reasons=reasons,
            recommendations=recommendations,
            guideline_source=src,
        )

    # Low Risk criteria
    reasons.append("No personal history of deep vein thrombosis or pulmonary embolism reported.")
    reasons.append("No family history of venous thromboembolism reported.")
    reasons.append("No current prolonged immobility reported.")

    recommendations.extend([
        "Maintain routine physical activity and mobility throughout the day.",
        "Practice healthy travel habits: stretch legs regularly and stay hydrated during long-distance flights or road trips.",
    ])
    return CategoryAssessment(
        category="blood_clot",
        status="LOW_RISK",
        label="Low Thromboembolic Risk Factor Profile",
        severity="LOW",
        reasons=reasons,
        recommendations=recommendations,
        guideline_source=src,
    )


# ---------------------------------------------------------------------------
# 5. Overall Synthesized Rule-Based Assessment
# ---------------------------------------------------------------------------

def evaluate_cardiovascular_rules(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """Executes the full suite of clinical rule assessments and synthesizes results.

    Parameters
    ----------
    inputs : Dict[str, Any]
        Dictionary containing inputs. May contain any subset of the 31 ML features
        plus the optional supplemental fields:
        - age, gender, diabetes_status, hba1c, total_cholesterol, hdl_cholesterol,
          high_cholesterol_history, hypertension_history, smoking_status, bmi
        - diabetes_type, diabetes_duration_years, fasting_blood_glucose
        - ldl_cholesterol, triglycerides
        - dvt_pe_history, family_clot_history, prolonged_immobility

    Returns
    -------
    Dict[str, Any]
        JSON-serializable dictionary conforming to RuleEvaluationResult structure.
    """
    age_val = _clean_float(inputs.get("age"))
    age_assessment = evaluate_age_group(age_val)
    diabetes_assessment = evaluate_diabetes_risk(inputs)
    cholesterol_assessment = evaluate_cholesterol_risk(inputs)
    blood_clot_assessment = evaluate_blood_clot_risk(inputs)

    categories = [diabetes_assessment, cholesterol_assessment, blood_clot_assessment]
    statuses = [c.status for c in categories]

    # Synthesize overall status
    if "HIGH_RISK" in statuses:
        overall_status = "HIGH_RISK"
        overall_severity = "HIGH"
        overall_label = "High Cardiometabolic Risk"
    elif "MODERATE_RISK" in statuses:
        overall_status = "MODERATE_RISK"
        overall_severity = "MODERATE"
        overall_label = "Moderate Cardiometabolic Risk"
    elif all(s == "INSUFFICIENT_INFORMATION" for s in statuses):
        overall_status = "INSUFFICIENT_INFORMATION"
        overall_severity = "INSUFFICIENT"
        overall_label = "Insufficient Information for Rule Assessment"
    elif "LOW_RISK" in statuses and "INSUFFICIENT_INFORMATION" in statuses:
        # Some categories evaluated low, but others lack data
        overall_status = "LOW_RISK_WITH_DATA_GAPS"
        overall_severity = "LOW"
        overall_label = "Low Evaluated Risk (Partial Data Available)"
    else:
        overall_status = "LOW_RISK"
        overall_severity = "LOW"
        overall_label = "Low Cardiometabolic Risk"

    # Compile summary reasons
    summary_reasons: List[str] = []
    summary_reasons.append(f"Age group: {age_assessment.label}.")
    for cat in categories:
        if cat.status == "HIGH_RISK":
            summary_reasons.append(f"{cat.category.replace('_', ' ').title()}: High risk ({cat.label}) — {'; '.join(cat.reasons[:2])}")
        elif cat.status == "MODERATE_RISK":
            summary_reasons.append(f"{cat.category.replace('_', ' ').title()}: Moderate risk ({cat.label}) — {'; '.join(cat.reasons[:2])}")
        elif cat.status == "INSUFFICIENT_INFORMATION":
            summary_reasons.append(f"{cat.category.replace('_', ' ').title()}: Insufficient information — {cat.reasons[0] if cat.reasons else 'Incomplete input'}")
        else:
            summary_reasons.append(f"{cat.category.replace('_', ' ').title()}: Low risk ({cat.label}).")

    # Compile category-specific recommendations
    preventive_recommendations: Dict[str, List[str]] = {
        "lifestyle_and_nutrition": [
            "Follow an evidence-based cardioprotective dietary pattern (Mediterranean or DASH) emphasizing whole grains, vegetables, legumes, lean proteins, and unsaturated fats (2019 ACC/AHA).",
            "Engage in at least 150 minutes per week of moderate-intensity aerobic exercise or 75 minutes of vigorous exercise.",
        ],
        "glycemic_health": list(diabetes_assessment.recommendations),
        "lipid_management": list(cholesterol_assessment.recommendations),
        "thromboembolic_and_mobility": list(blood_clot_assessment.recommendations),
    }

    # Add age-tailored guidance
    if age_assessment.group_code == "BELOW_30":
        preventive_recommendations["age_specific_focus"] = [
            "Young Adult Focus (18–29 years): Establish sustainable cardioprotective lifestyle patterns early.",
            "Emphasize baseline screening for familial lipid disorders (e.g. familial hypercholesterolemia) and metabolic risk factors to maximize lifetime cardiovascular health.",
        ]
    else:
        preventive_recommendations["age_specific_focus"] = [
            "Adult Focus (30+ years): Maintain regular cardiometabolic surveillance across blood pressure, fasting lipids, and glycemic indices.",
            "Calculate periodic clinical cardiovascular risk scores in partnership with your primary care provider.",
        ]

    metadata = {
        "ruleset_version": RULESET_VERSION,
        "guideline_sources": GUIDELINE_SOURCES,
        "assessed_categories": ["age_group", "diabetes", "cholesterol", "blood_clot"],
        "input_fields_evaluated": sorted(list(inputs.keys())),
    }

    result = RuleEvaluationResult(
        age_group=age_assessment,
        diabetes_assessment=diabetes_assessment,
        cholesterol_assessment=cholesterol_assessment,
        blood_clot_assessment=blood_clot_assessment,
        overall_status=overall_status,
        overall_label=overall_label,
        overall_severity=overall_severity,
        summary_reasons=summary_reasons,
        preventive_recommendations=preventive_recommendations,
        metadata=metadata,
        disclaimer=DISCLAIMER_TEXT,
    )
    return result.to_dict()

