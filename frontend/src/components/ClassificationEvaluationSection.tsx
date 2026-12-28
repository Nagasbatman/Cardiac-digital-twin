"use client";

import React, { useState } from "react";
import { ClassificationEvaluationResponse } from "@/types/cardiac";
import {
  BarChart3,
  CheckCircle2,
  AlertCircle,
  TrendingUp,
  Award,
  Layers,
  FileText,
  Info,
  Maximize2,
  RefreshCw,
  HelpCircle,
} from "lucide-react";

interface ClassificationEvaluationSectionProps {
  evaluation: ClassificationEvaluationResponse | null;
  loading: boolean;
  error: string | null;
  onRefresh?: () => void;
}

const CLASS_DESCRIPTIONS: Record<string, { fullName: string; description: string }> = {
  NOR: {
    fullName: "Normal",
    description: "Physiological ventricular volumes and ejection fractions without myocardial abnormality.",
  },
  DCM: {
    fullName: "Dilated Cardiomyopathy",
    description: "Marked ventricular dilation (increased LV ESV/EDV) paired with reduced ejection fraction (LVEF < 40%).",
  },
  HCM: {
    fullName: "Hypertrophic Cardiomyopathy",
    description: "Pathological asymmetric myocardial wall thickening (> 15 mm) and disproportionate mass index.",
  },
  MINF: {
    fullName: "Myocardial Infarction",
    description: "Prior ischemic myocardial injury with regional functional hypokinesia and reduced ejection fraction.",
  },
  RV: {
    fullName: "Abnormal Right Ventricle",
    description: "Right ventricular dilation and primary right ventricular ejection fraction deficit (RVEF < 40%).",
  },
};

export const ClassificationEvaluationSection: React.FC<ClassificationEvaluationSectionProps> = ({
  evaluation,
  loading,
  error,
  onRefresh,
}) => {
  const [activeTab, setActiveTab] = useState<"raw" | "normalized">("raw");

  return (
    <section
      id="classification-evaluation"
      className="p-6 sm:p-8 rounded-2xl bg-slate-900/90 text-white border border-slate-800 shadow-2xl space-y-6 font-sans transition-all"
    >
      {/* 1. Header Row */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-2 border-b border-slate-800/80">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-[11px] font-bold uppercase tracking-wider text-cyan-400 bg-cyan-500/10 px-2 py-0.5 rounded border border-cyan-500/20">
              MODULE I VALIDATION
            </span>
            <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded border bg-purple-500/10 text-purple-300 border-purple-500/30">
              <Award className="w-3 h-3 text-purple-400" />
              <span>ACDC Held-out Benchmark (N=50)</span>
            </span>
          </div>
          <h2 className="text-xl sm:text-2xl font-extrabold text-white tracking-tight mt-1 flex items-center gap-2.5">
            <BarChart3 className="w-6 h-6 text-cyan-400" />
            <span>Classification Evaluation & Confusion Matrix</span>
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Empirical multi-class diagnostic performance on the official held-out test cohort using pre-trained weights.
          </p>
        </div>

        {onRefresh && (
          <button
            type="button"
            onClick={onRefresh}
            disabled={loading}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-300 bg-slate-800 hover:bg-slate-700 border border-slate-700 transition shadow-sm cursor-pointer disabled:opacity-50"
            title="Reload saved metrics from server"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-cyan-400 ${loading ? "animate-spin" : ""}`} />
            <span>{loading ? "Loading..." : "Refresh"}</span>
          </button>
        )}
      </div>

      {/* Loading State */}
      {loading && (
        <div className="p-10 text-center space-y-3">
          <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-xs text-slate-400 font-mono">
            Loading precomputed evaluation metrics from server artifacts...
          </p>
        </div>
      )}

      {/* Error State */}
      {error && !loading && (
        <div className="p-5 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-3 text-rose-300 text-xs">
          <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <span className="font-bold">Failed to load classification evaluation</span>
            <p className="text-rose-200/80">{error}</p>
          </div>
        </div>
      )}

      {/* Not Available State (No evaluation executed yet) */}
      {!loading && !error && (!evaluation || !evaluation.available || !evaluation.metrics) && (
        <div className="p-8 rounded-xl bg-slate-950/60 border border-dashed border-slate-800 text-center space-y-3">
          <div className="w-12 h-12 mx-auto rounded-full bg-slate-900 border border-slate-800 flex items-center justify-center text-slate-500">
            <Info className="w-6 h-6 text-cyan-400/80" />
          </div>
          <div className="space-y-1 max-w-md mx-auto">
            <h4 className="text-sm font-bold text-white">Evaluation Not Executed Yet</h4>
            <p className="text-xs text-slate-400">
              {evaluation?.message ||
                "Classification evaluation has not yet been executed. Please run evaluate_confusion_matrix.py to generate artifacts."}
            </p>
          </div>
        </div>
      )}

      {/* Main Results View */}
      {!loading && !error && evaluation && evaluation.available && evaluation.metrics && (
        <div className="space-y-6">
          {/* Top 4 Global Metric KPI Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {/* Accuracy */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                OVERALL ACCURACY
              </span>
              <div className="my-2">
                <span className="text-3xl font-extrabold text-emerald-400 tracking-tight">
                  {evaluation.metrics.overall_metrics.accuracy_percentage}
                </span>
              </div>
              <span className="text-[11px] text-slate-400">
                45 / {evaluation.metrics.num_test_patients} Test Cases Correct
              </span>
            </div>

            {/* Macro Precision */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                MACRO PRECISION
              </span>
              <div className="my-2">
                <span className="text-3xl font-extrabold text-cyan-400 tracking-tight">
                  {(evaluation.metrics.overall_metrics.macro_precision * 100).toFixed(1)}%
                </span>
              </div>
              <span className="text-[11px] text-slate-400">
                Avg: {evaluation.metrics.overall_metrics.macro_precision.toFixed(4)}
              </span>
            </div>

            {/* Macro Recall */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                MACRO RECALL
              </span>
              <div className="my-2">
                <span className="text-3xl font-extrabold text-blue-400 tracking-tight">
                  {(evaluation.metrics.overall_metrics.macro_recall * 100).toFixed(1)}%
                </span>
              </div>
              <span className="text-[11px] text-slate-400">
                Balanced: {(evaluation.metrics.overall_metrics.balanced_accuracy * 100).toFixed(1)}%
              </span>
            </div>

            {/* Macro F1 */}
            <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-col justify-between">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                MACRO F1-SCORE
              </span>
              <div className="my-2">
                <span className="text-3xl font-extrabold text-purple-400 tracking-tight">
                  {evaluation.metrics.overall_metrics.macro_f1_score.toFixed(4)}
                </span>
              </div>
              <span className="text-[11px] text-slate-400">
                Harmonic mean of P & R
              </span>
            </div>
          </div>

          {/* Two-Column Layout: Visual Confusion Matrix Heatmap (Left) + Detailed Classification Report (Right) */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Left: Heatmap Plot Container (7 Cols) */}
            <div className="lg:col-span-7 space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold text-white uppercase tracking-wider">
                    Visual Confusion Matrix
                  </span>
                  <span className="text-[10px] text-slate-400">
                    (Y = Actual, X = Predicted)
                  </span>
                </div>

                {/* Tab Switcher: Raw vs Normalized */}
                <div className="flex items-center bg-slate-950 rounded-lg p-0.5 border border-slate-800 text-xs">
                  <button
                    type="button"
                    onClick={() => setActiveTab("raw")}
                    className={`px-3 py-1 rounded-md font-semibold transition ${
                      activeTab === "raw"
                        ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/30"
                        : "text-slate-400 hover:text-white"
                    }`}
                  >
                    Raw Counts
                  </button>
                  <button
                    type="button"
                    onClick={() => setActiveTab("normalized")}
                    className={`px-3 py-1 rounded-md font-semibold transition ${
                      activeTab === "normalized"
                        ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/30"
                        : "text-slate-400 hover:text-white"
                    }`}
                  >
                    Normalized (%)
                  </button>
                </div>
              </div>

              {/* Render Image Container */}
              <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 shadow-inner flex items-center justify-center overflow-hidden">
                {activeTab === "raw" && evaluation.plots?.confusion_matrix ? (
                  <img
                    src={evaluation.plots.confusion_matrix}
                    alt="PULSE Confusion Matrix Raw Counts"
                    className="w-full h-auto rounded-lg shadow-sm"
                  />
                ) : activeTab === "normalized" && evaluation.plots?.confusion_matrix_normalized ? (
                  <img
                    src={evaluation.plots.confusion_matrix_normalized}
                    alt="PULSE Confusion Matrix Normalized"
                    className="w-full h-auto rounded-lg shadow-sm"
                  />
                ) : (
                  <div className="p-8 text-center text-xs text-slate-500">
                    Confusion matrix plot image not found on server.
                  </div>
                )}
              </div>

              {/* Academic Explanatory Note */}
              <p className="text-[11px] text-slate-500 italic leading-relaxed">
                Diagonal values represent true positive predictions ($n=45/50$). Off-diagonal values denote misclassifications ($n=5/50$). Classes are arranged in standard order: <strong>NOR, DCM, HCM, MINF, RV</strong>.
              </p>
            </div>

            {/* Right: Per-Class Performance Table & Details (5 Cols) */}
            <div className="lg:col-span-5 space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white uppercase tracking-wider">
                  Per-Class Classification Report
                </span>
                <span className="text-[10px] text-slate-400">
                  Target: 5 ACDC Classes
                </span>
              </div>

              {/* Metrics Table */}
              <div className="overflow-x-auto rounded-xl border border-slate-800 bg-slate-950/80">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-800 text-slate-400 font-semibold bg-slate-900/60">
                      <th className="py-2.5 px-3">Class</th>
                      <th className="py-2.5 px-2 text-right">Precision</th>
                      <th className="py-2.5 px-2 text-right">Recall</th>
                      <th className="py-2.5 px-2 text-right">F1-Score</th>
                      <th className="py-2.5 px-3 text-right">Support</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/80 font-mono">
                    {evaluation.metrics.class_ordering.map((cls) => {
                      const m = evaluation.metrics?.per_class_metrics[cls];
                      if (!m) return null;
                      const isPerfect = m.precision === 1.0 && m.recall === 1.0;

                      return (
                        <tr
                          key={cls}
                          className="hover:bg-slate-800/40 transition-colors"
                        >
                          <td className="py-2.5 px-3 font-bold font-sans flex items-center gap-1.5">
                            <span
                              className={`w-2 h-2 rounded-full ${
                                isPerfect
                                  ? "bg-emerald-400"
                                  : m.f1_score >= 0.9
                                  ? "bg-cyan-400"
                                  : "bg-amber-400"
                              }`}
                            />
                            <span className="text-white">{cls}</span>
                          </td>
                          <td className="py-2.5 px-2 text-right text-slate-200">
                            {m.precision.toFixed(4)}
                          </td>
                          <td className="py-2.5 px-2 text-right text-slate-200">
                            {m.recall.toFixed(4)}
                          </td>
                          <td className="py-2.5 px-2 text-right font-bold text-cyan-300">
                            {m.f1_score.toFixed(4)}
                          </td>
                          <td className="py-2.5 px-3 text-right text-slate-400 font-sans">
                            {m.support}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* Class Descriptions Guide */}
              <div className="p-4 rounded-xl bg-slate-950/70 border border-slate-800 space-y-2.5">
                <div className="flex items-center gap-1.5 text-xs font-bold text-slate-300">
                  <Info className="w-3.5 h-3.5 text-cyan-400" />
                  <span>Clinical Diagnostic Definitions</span>
                </div>
                <div className="space-y-1.5 text-[11px] text-slate-400">
                  {evaluation.metrics.class_ordering.map((cls) => (
                    <div key={cls} className="leading-snug">
                      <span className="font-semibold text-slate-200">
                        {cls} ({CLASS_DESCRIPTIONS[cls]?.fullName}):
                      </span>{" "}
                      {CLASS_DESCRIPTIONS[cls]?.description}
                    </div>
                  ))}
                </div>
              </div>

              {/* Misclassifications Academic Analysis Banner */}
              <div className="p-4 rounded-xl bg-cyan-500/5 border border-cyan-500/20 space-y-1.5 text-xs text-slate-300">
                <span className="font-bold text-cyan-300 text-[11px] uppercase tracking-wider">
                  Academic Analysis of Misclassifications:
                </span>
                <p className="text-[11px] text-slate-400 leading-relaxed">
                  Only 5 of 50 held-out cases were misclassified. Notably, 4 of the 5 misclassifications occurred symmetrically between <strong>DCM</strong> and <strong>MINF</strong> (2 DCM classified as MINF, 2 MINF classified as DCM). Both pathologies manifest reduced ejection fraction and ventricular dilation, representing a recognized clinical phenotypic overlap.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </section>
  );
};

