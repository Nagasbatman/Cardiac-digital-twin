"use client";

import React from "react";
import { HeartTabularResponse } from "@/types/heart_tabular";
import {
  CheckCircle2,
  Download,
  Info,
  TrendingUp,
  TrendingDown,
  ArrowRight,
  AlertTriangle,
  Database,
  ShieldCheck,
  AlertCircle,
  Sparkles,
  BookOpen,
  HeartHandshake,
  Clock,
  Layers,
} from "lucide-react";

interface TabularResultCardProps {
  result: HeartTabularResponse;
}

const FEATURE_DISPLAY_NAMES: Record<string, string> = {
  age: "Age",
  gender: "Gender",
  ethnicity: "Ethnicity",
  education_level: "Education Level",
  poverty_income_ratio: "Poverty Income Ratio",
  bmi: "Body Mass Index (BMI)",
  waist_cm: "Waist Circumference",
  height_cm: "Height",
  systolic_bp: "Bp Systolic",
  diastolic_bp: "Bp Diastolic",
  resting_heart_rate: "Resting Heart Rate",
  total_cholesterol: "Total Cholesterol",
  hdl_cholesterol: "HDL Cholesterol",
  hba1c: "HbA1c",
  serum_creatinine: "Serum Creatinine",
  uric_acid: "Uric Acid",
  albumin_creatinine_ratio: "Albumin-to-Creatinine Ratio (ACR)",
  white_blood_cells: "White Blood Cells",
  hemoglobin: "Hemoglobin",
  rdw: "Red Cell Distribution Width (RDW)",
  smoking_status: "Smoking Status",
  physically_active: "Physically Active",
  hypertension_history: "Hypertension History",
  high_cholesterol_history: "High Cholesterol History",
  diabetes_status: "Diabetes",
  stroke_history: "Stroke History",
  family_history_chd: "Family History CHD",
  general_health: "General Health",
  chest_pain_type: "Chest Pain Type",
  severe_chest_pain: "Severe Chest Pain",
  sob_on_exertion: "Shortness of Breath (Exertion)",
  pulse_pressure: "Pulse Pressure",
  non_hdl_cholesterol: "Non-HDL Cholesterol",
  tc_hdl_ratio: "Total / HDL Ratio",
  waist_to_height_ratio: "Waist-to-Height Ratio",
  egfr: "eGFR",
  log_acr: "Log ACR",
  risk_factor_count: "Total Risk Factors",
};

export const TabularResultCard: React.FC<TabularResultCardProps> = ({ result }) => {
  const prob = result.probability ?? 0;
  const threshold = result.threshold ?? 0.2003;
  const probPercent = (prob * 100).toFixed(0);
  const thresholdPercent = (threshold * 100).toFixed(1);

  // Position on the continuum where halfway (50%) = threshold
  let continuumPercent = 0;
  if (prob <= threshold) {
    continuumPercent = threshold > 0 ? (prob / threshold) * 50 : 0;
  } else {
    continuumPercent = 50 + ((prob - threshold) / (1 - threshold)) * 50;
  }
  continuumPercent = Math.min(100, Math.max(0, continuumPercent));

  const isPositive = result.positive ?? prob >= threshold;
  const isHighRisk = result.label === "High Risk";
  const isMediumRisk = result.label === "Medium Risk";
  const isLowRisk = result.label === "Low Risk";
  const isReview = result.status === "review";

  const handleDownloadJson = () => {
    const dataStr =
      "data:text/json;charset=utf-8," +
      encodeURIComponent(JSON.stringify(result, null, 2));
    const downloadAnchor = document.createElement("a");
    downloadAnchor.setAttribute("href", dataStr);
    downloadAnchor.setAttribute(
      "download",
      `heart_disease_prediction_${Date.now()}.json`
    );
    document.body.appendChild(downloadAnchor);
    downloadAnchor.click();
    downloadAnchor.remove();
  };

  return (
    <div
      id="tabular-result-card"
      className="p-6 sm:p-8 rounded-2xl bg-slate-900/80 text-white border border-slate-800 shadow-2xl space-y-6 font-sans transition-all"
    >
      {/* 1. Header Row */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-1">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-[11px] font-bold uppercase tracking-wider text-rose-400 bg-rose-500/10 px-2 py-0.5 rounded border border-rose-500/20">
              MODULE II EVALUATION
            </span>
            {result.persistence && (
              <span
                className={`inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded border ${
                  result.persistence.saved
                    ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/30"
                    : "bg-slate-800 text-slate-400 border-slate-700"
                }`}
              >
                <Database className="w-3 h-3" />
                <span>
                  {result.persistence.saved
                    ? "Saved to Database (pulse.risk_assessments)"
                    : "Database Persistence Offline"}
                </span>
              </span>
            )}
          </div>
          <h2 className="text-xl sm:text-2xl font-extrabold text-white tracking-tight mt-1">
            Cardiovascular Risk & Clinical Assessment
          </h2>
        </div>

        <div className="flex items-center gap-2.5">
          {/* Status Pill */}
          <div
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold ${
              isReview
                ? "bg-purple-500/15 text-purple-300 border border-purple-500/30"
                : isPositive
                ? "bg-amber-500/20 text-amber-300 border border-amber-500/40"
                : "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
            }`}
          >
            {isReview ? (
              <AlertTriangle className="w-3.5 h-3.5 text-purple-400" />
            ) : (
              <CheckCircle2
                className={`w-3.5 h-3.5 ${
                  isPositive ? "text-amber-400" : "text-emerald-400"
                }`}
              />
            )}
            <span>
              {isReview
                ? "Status: Review Required"
                : isPositive
                ? "Status: Screen Positive"
                : "Status: Screen Negative"}
            </span>
          </div>

          {/* Download JSON Button */}
          <button
            type="button"
            onClick={handleDownloadJson}
            className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg text-xs font-medium text-slate-300 bg-slate-800 hover:bg-slate-700 border border-slate-700 transition-colors shadow-sm cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-slate-400" />
            <span>Download JSON</span>
          </button>
        </div>
      </div>

      {/* 2. Top 3 Metric Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Card 1: Estimated Risk */}
        <div className="p-5 rounded-2xl bg-slate-950/80 border border-slate-800 shadow-sm flex flex-col justify-between">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400">
            ESTIMATED CVD RISK
          </div>
          <div className="my-2">
            <span
              className={`text-4xl font-extrabold tracking-tight ${
                isReview
                  ? "text-purple-400"
                  : isHighRisk
                  ? "text-rose-400"
                  : isMediumRisk
                  ? "text-amber-400"
                  : "text-emerald-400"
              }`}
            >
              {result.probability !== null ? `${probPercent}%` : "Review"}
            </span>
          </div>
          <div className="text-xs text-slate-400 font-medium">
            Calibrated P(Disease)
          </div>
        </div>

        {/* Card 2: Decision Band */}
        <div className="p-5 rounded-2xl bg-slate-950/80 border border-slate-800 shadow-sm flex flex-col justify-between">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400">
            DECISION BAND
          </div>
          <div className="my-2">
            <span className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              {isReview ? "Outlier (Review)" : result.label || "Indeterminate"}
            </span>
          </div>
          <div className="text-xs text-slate-400 font-medium">
            Threshold: {thresholdPercent}%
          </div>
        </div>

        {/* Card 3: Routing Action */}
        <div className="p-5 rounded-2xl bg-slate-950/80 border border-slate-800 shadow-sm flex flex-col justify-between">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400">
            ROUTING ACTION
          </div>
          <div className="my-2">
            <div className="text-sm sm:text-base font-bold text-cyan-400 flex items-center gap-1.5">
              <span className="text-base">→</span>
              <span>
                {isReview
                  ? "Manual Clinical Review"
                  : isPositive
                  ? "Refer for Cardiology Work-up"
                  : "Routine Preventive Care"}
              </span>
            </div>
          </div>
          <div className="text-xs text-slate-400 font-medium">
            {isReview
              ? "Atypical clinical profile flagged"
              : isPositive
              ? "ECG + stress tests advised"
              : "Standard annual primary check-up"}
          </div>
        </div>
      </div>

      {/* 3. Risk Continuum Progress Bar */}
      <div className="space-y-1.5 pt-1">
        <div className="flex items-center justify-between text-xs sm:text-sm font-semibold text-slate-300">
          <span>Risk Continuum</span>
          <span>Routing Threshold: {thresholdPercent}%</span>
        </div>

        {/* The Bar with Halfway Divider */}
        <div className="relative w-full h-3.5 bg-slate-800 rounded-full overflow-hidden border border-slate-700">
          {/* Halfway Divider Line */}
          <div
            className="absolute top-0 bottom-0 w-0.5 bg-slate-600 z-20"
            style={{ left: "50%" }}
          />

          {/* Filled progress bar */}
          <div
            className="h-full rounded-full transition-all duration-700 bg-gradient-to-r from-[#e11d48] to-[#be123c]"
            style={{ width: `${continuumPercent}%` }}
          />
        </div>

        {/* Continuum Labels */}
        <div className="flex items-center justify-between text-[11px] text-slate-500 font-medium pt-0.5">
          <span>0% (Lowest Risk)</span>
          <span className="text-slate-300 font-semibold text-center">
            ▲ Halfway = Routing Threshold
          </span>
          <span>100% (High Risk)</span>
        </div>
      </div>

      {/* 4. Action Recommended Banner */}
      <div className="p-4 sm:p-5 rounded-xl bg-amber-500/10 border border-amber-500/20 shadow-sm">
        <div className="text-[11px] font-bold uppercase tracking-wider text-amber-400 mb-1">
          ACTION RECOMMENDED
        </div>
        <p className="text-sm sm:text-base font-medium text-amber-200 leading-relaxed">
          {result.message}
        </p>
      </div>

      {/* 5. What moved this patient's risk? Table */}
      <div className="space-y-3 pt-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-5 h-5 rounded-full bg-slate-800 flex items-center justify-center text-cyan-400">
              <Info className="w-4 h-4" />
            </div>
            <h3 className="text-sm sm:text-base font-bold text-white">
              What moved this patient's risk?
            </h3>
          </div>
          <span className="text-xs text-slate-400 font-medium">
            Top {result.factors?.length ?? 5} influence factors
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs sm:text-sm">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 font-semibold">
                <th className="py-2.5 pr-4">Biomarker / Feature</th>
                <th className="py-2.5 px-4">This Patient</th>
                <th className="py-2.5 px-4">Population Reference</th>
                <th className="py-2.5 pl-4 text-right">Risk Impact</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800">
              {result.factors && result.factors.length > 0 ? (
                result.factors.map((factor, idx) => {
                  const featureName =
                    FEATURE_DISPLAY_NAMES[factor.feature] ||
                    factor.feature
                      .replace(/_/g, " ")
                      .replace(/\b\w/g, (c) => c.toUpperCase());

                  const patientVal =
                    factor.value ?? factor.patient_value ?? "—";
                  const referenceVal =
                    factor.typical ?? factor.reference_value ?? "none";

                  // Format impact e.g. +25.6 pts
                  let impactStr = factor.impact;
                  let isPositiveEffect = true;
                  if (!impactStr && factor.effect !== undefined) {
                    const pts = factor.effect * 100;
                    isPositiveEffect = pts >= 0;
                    impactStr = `${pts >= 0 ? "+" : ""}${pts.toFixed(1)} pts`;
                  } else if (impactStr) {
                    isPositiveEffect = !impactStr.startsWith("-");
                  }

                  return (
                    <tr key={idx} className="hover:bg-slate-800/50 transition-colors">
                      <td className="py-3 pr-4 font-medium text-slate-200">
                        {featureName}
                      </td>
                      <td className="py-3 px-4 text-slate-200">
                        {String(patientVal)}
                      </td>
                      <td className="py-3 px-4 text-slate-400">
                        {String(referenceVal)}
                      </td>
                      <td className="py-3 pl-4 text-right">
                        <span
                          className={`font-semibold inline-flex items-center gap-1 ${
                            isPositiveEffect
                              ? "text-rose-400"
                              : "text-emerald-400"
                          }`}
                        >
                          {isPositiveEffect ? (
                            <TrendingUp className="w-3.5 h-3.5 inline text-rose-400" />
                          ) : (
                            <TrendingDown className="w-3.5 h-3.5 inline text-emerald-400" />
                          )}
                          <span>{impactStr}</span>
                        </span>
                      </td>
                    </tr>
                  );
                })
              ) : (
                <tr>
                  <td colSpan={4} className="py-4 text-center text-slate-400">
                    No significant risk-shifting factors identified for this profile.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        {/* Methodology Footer Note */}
        <p className="text-[11px] text-slate-500 italic pt-2 leading-relaxed">
          Methodology: what-if: effect = probability for this patient - probability
          with this one value replaced by the typical training patient's (median, or
          most common answer)
        </p>
      </div>

      {/* 4. Rule-Based Clinical Assessment Section (Evidence-Based Guidelines) */}
      {result.rule_based_assessment && (
        <div className="pt-4 border-t border-slate-800 space-y-6">
          {/* Section Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-emerald-400" />
                <h3 className="text-lg sm:text-xl font-bold text-white tracking-tight">
                  Guideline-Driven Clinical Assessment
                </h3>
                <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-emerald-500/10 text-emerald-300 border border-emerald-500/20">
                  Ruleset v{result.rule_based_assessment.metadata?.ruleset_version || "1.0.0"}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                Deterministic clinical rules evaluated independently from the CDC NHANES statistical model.
              </p>
            </div>

            {/* Overall Synthesized Status Badge */}
            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-400">Synthesized Status:</span>
              <span
                className={`px-3 py-1 rounded-full text-xs font-bold border ${
                  result.rule_based_assessment.overall_status === "HIGH_RISK"
                    ? "bg-rose-500/20 text-rose-300 border-rose-500/40"
                    : result.rule_based_assessment.overall_status === "MODERATE_RISK"
                    ? "bg-amber-500/20 text-amber-300 border-amber-500/40"
                    : result.rule_based_assessment.overall_status === "INSUFFICIENT_INFORMATION"
                    ? "bg-slate-800 text-slate-300 border-slate-700"
                    : "bg-emerald-500/20 text-emerald-300 border-emerald-500/40"
                }`}
              >
                {result.rule_based_assessment.overall_label}
              </span>
            </div>
          </div>

          {/* Age Group Stratification Banner */}
          {result.rule_based_assessment.age_group && (
            <div className="p-4 rounded-xl bg-slate-950/70 border border-slate-800 flex items-start gap-3">
              <BookOpen className="w-4 h-4 text-cyan-400 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold text-cyan-300 uppercase tracking-wider">
                    Age Stratification:
                  </span>
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-300 border border-cyan-500/20">
                    {result.rule_based_assessment.age_group.label}
                  </span>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  {result.rule_based_assessment.age_group.clinical_context}
                </p>
              </div>
            </div>
          )}

          {/* Three Clinical Domain Cards */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            {/* Domain 1: Diabetes & Glycemic Risk */}
            {result.rule_based_assessment.diabetes_assessment && (
              <div className="p-5 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between space-y-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2 border-b border-slate-800/80 pb-2">
                    <span className="text-xs font-bold text-slate-400 uppercase tracking-wider">
                      Diabetes & Glycemic Profile
                    </span>
                    <span
                      className={`text-[11px] font-bold px-2 py-0.5 rounded border ${
                        result.rule_based_assessment.diabetes_assessment.status === "HIGH_RISK"
                          ? "bg-rose-500/20 text-rose-300 border-rose-500/30"
                          : result.rule_based_assessment.diabetes_assessment.status === "MODERATE_RISK"
                          ? "bg-amber-500/20 text-amber-300 border-amber-500/30"
                          : result.rule_based_assessment.diabetes_assessment.status === "INSUFFICIENT_INFORMATION"
                          ? "bg-slate-800 text-slate-400 border-slate-700"
                          : "bg-emerald-500/20 text-emerald-300 border-emerald-500/30"
                      }`}
                    >
                      {result.rule_based_assessment.diabetes_assessment.severity}
                    </span>
                  </div>
                  <h4 className="text-sm font-semibold text-white">
                    {result.rule_based_assessment.diabetes_assessment.label}
                  </h4>
                  <ul className="space-y-1.5 text-xs text-slate-300 pt-1">
                    {result.rule_based_assessment.diabetes_assessment.reasons.map((r, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <span className="text-cyan-400 font-bold shrink-0">•</span>
                        <span>{r}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="text-[10px] text-slate-500 italic pt-2 border-t border-slate-800/60">
                  Ref: ADA Standards of Care in Diabetes (2024)
                </div>
              </div>
            )}

            {/* Domain 2: Cholesterol & Lipid Risk */}
            {result.rule_based_assessment.cholesterol_assessment && (
              <div className="p-5 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between space-y-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2 border-b border-slate-800/80 pb-2">
                    <span className="text-xs font-bold text-slate-400 uppercase tracking-wider">
                      Cholesterol & Lipid Risk
                    </span>
                    <span
                      className={`text-[11px] font-bold px-2 py-0.5 rounded border ${
                        result.rule_based_assessment.cholesterol_assessment.status === "HIGH_RISK"
                          ? "bg-rose-500/20 text-rose-300 border-rose-500/30"
                          : result.rule_based_assessment.cholesterol_assessment.status === "MODERATE_RISK"
                          ? "bg-amber-500/20 text-amber-300 border-amber-500/30"
                          : result.rule_based_assessment.cholesterol_assessment.status === "INSUFFICIENT_INFORMATION"
                          ? "bg-slate-800 text-slate-400 border-slate-700"
                          : "bg-emerald-500/20 text-emerald-300 border-emerald-500/30"
                      }`}
                    >
                      {result.rule_based_assessment.cholesterol_assessment.severity}
                    </span>
                  </div>
                  <h4 className="text-sm font-semibold text-white">
                    {result.rule_based_assessment.cholesterol_assessment.label}
                  </h4>
                  <ul className="space-y-1.5 text-xs text-slate-300 pt-1">
                    {result.rule_based_assessment.cholesterol_assessment.reasons.map((r, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <span className="text-cyan-400 font-bold shrink-0">•</span>
                        <span>{r}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="text-[10px] text-slate-500 italic pt-2 border-t border-slate-800/60">
                  Ref: 2018 AHA/ACC Blood Cholesterol Guidelines
                </div>
              </div>
            )}

            {/* Domain 3: Blood Clot & Thromboembolic Risk */}
            {result.rule_based_assessment.blood_clot_assessment && (
              <div className="p-5 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between space-y-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2 border-b border-slate-800/80 pb-2">
                    <span className="text-xs font-bold text-slate-400 uppercase tracking-wider">
                      Blood Clot (VTE) Risk
                    </span>
                    <span
                      className={`text-[11px] font-bold px-2 py-0.5 rounded border ${
                        result.rule_based_assessment.blood_clot_assessment.status === "HIGH_RISK"
                          ? "bg-rose-500/20 text-rose-300 border-rose-500/30"
                          : result.rule_based_assessment.blood_clot_assessment.status === "MODERATE_RISK"
                          ? "bg-amber-500/20 text-amber-300 border-amber-500/30"
                          : result.rule_based_assessment.blood_clot_assessment.status === "INSUFFICIENT_INFORMATION"
                          ? "bg-purple-500/20 text-purple-300 border-purple-500/30"
                          : "bg-emerald-500/20 text-emerald-300 border-emerald-500/30"
                      }`}
                    >
                      {result.rule_based_assessment.blood_clot_assessment.severity}
                    </span>
                  </div>
                  <h4 className="text-sm font-semibold text-white">
                    {result.rule_based_assessment.blood_clot_assessment.label}
                  </h4>
                  <ul className="space-y-1.5 text-xs text-slate-300 pt-1">
                    {result.rule_based_assessment.blood_clot_assessment.reasons.map((r, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <span className="text-cyan-400 font-bold shrink-0">•</span>
                        <span>{r}</span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="text-[10px] text-slate-500 italic pt-2 border-t border-slate-800/60">
                  Ref: CHEST VTE Guidelines & Caprini Model
                </div>
              </div>
            )}
          </div>

          {/* Preventive Clinical Recommendations */}
          {result.rule_based_assessment.preventive_recommendations && (
            <div className="p-5 rounded-xl bg-slate-950/70 border border-slate-800 space-y-4">
              <div className="flex items-center gap-2 border-b border-slate-800 pb-2">
                <HeartHandshake className="w-4 h-4 text-cyan-400" />
                <h4 className="text-sm font-bold text-white uppercase tracking-wider">
                  Category-Specific Preventive Recommendations
                </h4>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs text-slate-300">
                {/* Lifestyle & Nutrition */}
                <div className="space-y-1.5">
                  <span className="font-semibold text-cyan-300">Cardioprotective Nutrition & Activity:</span>
                  <ul className="list-disc list-inside space-y-1 text-slate-400 pl-1">
                    {result.rule_based_assessment.preventive_recommendations.lifestyle_and_nutrition?.map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>

                {/* Glycemic Health */}
                <div className="space-y-1.5">
                  <span className="font-semibold text-cyan-300">Glycemic Surveillance:</span>
                  <ul className="list-disc list-inside space-y-1 text-slate-400 pl-1">
                    {result.rule_based_assessment.preventive_recommendations.glycemic_health?.slice(0, 2).map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>

                {/* Lipid Management */}
                <div className="space-y-1.5">
                  <span className="font-semibold text-cyan-300">Lipid Optimization:</span>
                  <ul className="list-disc list-inside space-y-1 text-slate-400 pl-1">
                    {result.rule_based_assessment.preventive_recommendations.lipid_management?.slice(0, 2).map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>

                {/* Mobility & Thromboembolic */}
                <div className="space-y-1.5">
                  <span className="font-semibold text-cyan-300">Venous Mobility & Travel:</span>
                  <ul className="list-disc list-inside space-y-1 text-slate-400 pl-1">
                    {result.rule_based_assessment.preventive_recommendations.thromboembolic_and_mobility?.slice(0, 2).map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          )}

          {/* Clinical Non-Diagnostic Disclaimer */}
          <div className="p-4 rounded-xl bg-amber-500/5 border border-amber-500/20 text-amber-200/90 text-xs flex items-start gap-3">
            <ShieldCheck className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
            <div className="space-y-1">
              <span className="font-bold text-amber-300 uppercase tracking-wider text-[11px]">
                Clinical Screening Notice:
              </span>
              <p className="text-[11px] leading-relaxed text-amber-200/80">
                {result.rule_based_assessment.disclaimer}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
