#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PULSE Module I — Cardiac MRI Classification Confusion Matrix Evaluation
========================================================================
Evaluates the pre-trained cardiac MRI diagnosis classifier on the official
ACDC held-out test set (50 patients).

Generates:
  1. confusion_matrix.png (Raw counts heatmap)
  2. confusion_matrix_normalized.png (Normalized percentage heatmap)
  3. classification_report.txt (Full per-class precision, recall, f1, support)
  4. evaluation_metrics.json (Machine-readable summary of all metrics)

Usage:
  python evaluate_confusion_matrix.py
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

import joblib
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

# Resolve paths relative to this script
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR
CHECKPOINT_PATH = REPO_ROOT / "checkpoints" / "diagnosis_classifier.joblib"
FEATURES_PATH = REPO_ROOT / "diagnosis_features_ensemble.json"
OUTPUT_DIR = REPO_ROOT / "artifacts" / "evaluation"

EXPECTED_CLASSES = ["NOR", "DCM", "HCM", "MINF", "RV"]


def plot_confusion_matrix_custom(
    cm: np.ndarray,
    classes: list[str],
    title: str,
    output_path: Path,
    normalize: bool = False,
    cmap: str = "Blues",
) -> None:
    """Renders a clean, high-resolution confusion matrix heatmap without external dependencies."""
    fig, ax = plt.subplots(figsize=(7, 6), dpi=300)

    display_cm = cm.astype("float") / cm.sum(axis=1)[:, np.newaxis] if normalize else cm

    im = ax.imshow(display_cm, interpolation="nearest", cmap=cmap)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(labelsize=10)
    if normalize:
        cbar.set_label("Normalized Proportion (Recall)", fontsize=11, fontweight="bold")
    else:
        cbar.set_label("Patient Count", fontsize=11, fontweight="bold")

    ax.set_xticks(np.arange(len(classes)))
    ax.set_yticks(np.arange(len(classes)))
    ax.set_xticklabels(classes, fontsize=11, fontweight="bold")
    ax.set_yticklabels(classes, fontsize=11, fontweight="bold")

    ax.set_xlabel("Predicted Class", fontsize=12, fontweight="bold", labelpad=10)
    ax.set_ylabel("True (Actual) Class", fontsize=12, fontweight="bold", labelpad=10)
    ax.set_title(title, fontsize=13, fontweight="bold", pad=14)

    # Add text annotations inside cells
    thresh = display_cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            raw_val = cm[i, j]
            if normalize:
                pct = display_cm[i, j] * 100.0
                text = f"{pct:.1f}%\n(n={raw_val})"
            else:
                text = str(raw_val)

            color = "white" if display_cm[i, j] > thresh else "black"
            ax.text(
                j,
                i,
                text,
                ha="center",
                va="center",
                color=color,
                fontsize=11,
                fontweight="bold" if i == j else "normal",
            )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {output_path}")


def main() -> int:
    print("=" * 70)
    print("PULSE Module I: Cardiac MRI Classification Confusion Matrix Evaluation")
    print("=" * 70)

    # 1. Verify required files
    if not CHECKPOINT_PATH.exists():
        print(f"ERROR: Model checkpoint not found at: {CHECKPOINT_PATH}")
        return 1
    if not FEATURES_PATH.exists():
        print(f"ERROR: Features file not found at: {FEATURES_PATH}")
        return 1

    # 2. Load model bundle
    print(f"\n[1/5] Loading pre-trained classifier from:\n      {CHECKPOINT_PATH}")
    bundle = joblib.load(CHECKPOINT_PATH)
    model = bundle.get("model")
    feat_keys = bundle.get("feat_keys", [])
    cls_names = bundle.get("cls_names", EXPECTED_CLASSES)

    if model is None:
        print("ERROR: Model object missing in saved checkpoint bundle.")
        return 1

    print(f"      Model type: {type(model).__name__}")
    print(f"      Target classes: {cls_names}")
    print(f"      Input features: {len(feat_keys)} clinical biomarkers")

    # 3. Load official test dataset
    print(f"\n[2/5] Loading patient biomarker features from:\n      {FEATURES_PATH}")
    with open(FEATURES_PATH, "r", encoding="utf-8") as f:
        rows = json.load(f)

    train_rows = [r for r in rows if r.get("split") == "train"]
    test_rows = [r for r in rows if r.get("split") == "test"]

    print(f"      Total patients available: {len(rows)}")
    print(f"      Training split (excluded): {len(train_rows)} patients")
    print(f"      Test split (held-out):     {len(test_rows)} patients")

    if not test_rows:
        print("ERROR: No test split rows found in dataset.")
        return 1

    # Extract test features and ground-truth labels
    X_test = np.array([[r["feat_pred"].get(k, 0.0) for k in feat_keys] for r in test_rows], dtype=float)
    X_test = np.nan_to_num(X_test, nan=0.0, posinf=0.0, neginf=0.0)
    y_test = np.array([r["label"] for r in test_rows], dtype=int)
    patient_ids = [r.get("pid", f"test_{i}") for i, r in enumerate(test_rows)]

    # 4. Run inference
    print("\n[3/5] Executing inference on held-out test set...")
    y_pred = model.predict(X_test)

    # Class ordering strictly enforced: NOR, DCM, HCM, MINF, RV (indices 0, 1, 2, 3, 4)
    labels = list(range(len(cls_names)))
    cm_raw = confusion_matrix(y_test, y_pred, labels=labels)

    # 5. Compute metrics
    acc = accuracy_score(y_test, y_pred)
    bacc = balanced_accuracy_score(y_test, y_pred)
    prec_macro, rec_macro, f1_macro, _ = precision_recall_fscore_support(
        y_test, y_pred, average="macro", zero_division=0
    )
    prec_weighted, rec_weighted, f1_weighted, _ = precision_recall_fscore_support(
        y_test, y_pred, average="weighted", zero_division=0
    )
    clf_rep_dict = classification_report(
        y_test, y_pred, target_names=cls_names, output_dict=True, zero_division=0
    )
    clf_rep_text = classification_report(
        y_test, y_pred, target_names=cls_names, digits=4, zero_division=0
    )

    print("\n" + "=" * 70)
    print("EVALUATION RESULTS (Official Held-Out Test Set, n=50)")
    print("=" * 70)
    print(f"Overall Accuracy:        {acc * 100:.2f}% ({np.trace(cm_raw)} / {len(y_test)} correct)")
    print(f"Balanced Accuracy:       {bacc * 100:.2f}%")
    print(f"Macro Precision:         {prec_macro:.4f}")
    print(f"Macro Recall:            {rec_macro:.4f}")
    print(f"Macro F1-Score:          {f1_macro:.4f}")
    print(f"Weighted F1-Score:       {f1_weighted:.4f}")
    print("\nPer-Class Breakdown:")
    for cls in cls_names:
        metrics = clf_rep_dict[cls]
        print(
            f"  - {cls:<5}: Precision={metrics['precision']:.4f}, "
            f"Recall={metrics['recall']:.4f}, F1={metrics['f1-score']:.4f}, "
            f"Support={int(metrics['support'])}"
        )

    print("\nConfusion Matrix (Rows = Ground Truth, Columns = Predicted):")
    print(f"Classes: {cls_names}")
    print(cm_raw)

    # 6. Save results to output directory
    print(f"\n[4/5] Saving evaluation artifacts to:\n      {OUTPUT_DIR}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    cm_raw_path = OUTPUT_DIR / "confusion_matrix.png"
    cm_norm_path = OUTPUT_DIR / "confusion_matrix_normalized.png"
    report_path = OUTPUT_DIR / "classification_report.txt"
    metrics_path = OUTPUT_DIR / "evaluation_metrics.json"

    # Save Plots
    plot_confusion_matrix_custom(
        cm_raw,
        cls_names,
        "PULSE Cardiac MRI Classification — Confusion Matrix\n(ACDC Held-out Test Set, N=50)",
        cm_raw_path,
        normalize=False,
        cmap="Blues",
    )
    plot_confusion_matrix_custom(
        cm_raw,
        cls_names,
        "PULSE Cardiac MRI Classification — Normalized Confusion Matrix\n(Recall % per Class)",
        cm_norm_path,
        normalize=True,
        cmap="Blues",
    )

    # Save Classification Report Text
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("PULSE Module I — Cardiac MRI Classification Report\n")
        f.write("=" * 60 + "\n")
        f.write(f"Model Checkpoint: {CHECKPOINT_PATH.name}\n")
        f.write(f"Dataset: ACDC Held-out Test Set (n={len(y_test)})\n")
        f.write(f"Features: 23 Clinical Biomarkers from 2.5D PULSE Segmentation\n")
        f.write(f"Class Ordering: {', '.join(cls_names)}\n")
        f.write("=" * 60 + "\n\n")
        f.write(clf_rep_text + "\n\n")
        f.write("Confusion Matrix (rows = Ground Truth, cols = Predicted):\n")
        f.write(f"{cls_names}\n")
        f.write(np.array2string(cm_raw, separator=", ") + "\n")
    print(f"Saved: {report_path}")

    # Save Metrics JSON
    per_class_summary = {}
    for cls in cls_names:
        per_class_summary[cls] = {
            "precision": round(clf_rep_dict[cls]["precision"], 4),
            "recall": round(clf_rep_dict[cls]["recall"], 4),
            "f1_score": round(clf_rep_dict[cls]["f1-score"], 4),
            "support": int(clf_rep_dict[cls]["support"]),
        }

    # Identify exact misclassifications for presentation clarity
    misclassified_patients = []
    for pid, y_t, y_p in zip(patient_ids, y_test, y_pred):
        if y_t != y_p:
            misclassified_patients.append({
                "patient_id": pid,
                "ground_truth": cls_names[y_t],
                "predicted": cls_names[y_p],
            })

    metrics_payload = {
        "model": "Soft-Voting Ensemble of 10 Random Forests (n=600 each)",
        "checkpoint": str(CHECKPOINT_PATH.relative_to(REPO_ROOT)),
        "dataset": "ACDC Official Held-Out Test Set",
        "num_test_patients": len(y_test),
        "overall_metrics": {
            "accuracy": round(float(acc), 4),
            "accuracy_percentage": f"{acc * 100:.2f}%",
            "balanced_accuracy": round(float(bacc), 4),
            "macro_precision": round(float(prec_macro), 4),
            "macro_recall": round(float(rec_macro), 4),
            "macro_f1_score": round(float(f1_macro), 4),
            "weighted_f1_score": round(float(f1_weighted), 4),
        },
        "class_ordering": cls_names,
        "per_class_metrics": per_class_summary,
        "confusion_matrix_raw": cm_raw.tolist(),
        "confusion_matrix_normalized": (
            cm_raw.astype(float) / cm_raw.sum(axis=1)[:, np.newaxis]
        ).round(4).tolist(),
        "misclassifications_count": len(misclassified_patients),
        "misclassifications": misclassified_patients,
    }

    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics_payload, f, indent=2)
    print(f"Saved: {metrics_path}")

    print("\n[5/5] All evaluation artifacts successfully generated!")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    sys.exit(main())

