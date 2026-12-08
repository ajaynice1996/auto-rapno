#!/usr/bin/env python3
"""
Run the four configured nnU-Net v2 models and build a four-model
voxel-wise union ensemble.

Models:
    nnunet_baseline
    resencunet_l
    primus_v2s
    primus_v3s

Individual predictions:
    <model_dir>/fold_<fold>/predictions/<subject>.nii.gz

Ensemble:
    nnUNet_results/prediction/<subject>.nii.gz

Per-class union masks:
    nnUNet_results/prediction/ensemble_details/<subject>/
        ET_union.nii.gz
        NET_union.nii.gz
        CC_union.nii.gz
        ED_union.nii.gz

Optional validation:
    --validate

Ground truth is read from a path configured in config.py.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import os
import sys
import traceback

from pathlib import Path
from datetime import datetime

import nibabel as nib
import numpy as np

from scipy.ndimage import binary_erosion, distance_transform_edt


# ---------------------------------------------------------------------
# Project configuration
# ---------------------------------------------------------------------

from config import (
    DATASET_NAME,
    MODELS,
)

REPO_ROOT = Path(__file__).resolve().parent

EXPECTED_MODELS = (
    "nnunet_baseline",
    "resencunet_l",
    "primus_v2s",
    "primus_v3s",
)

LABELS = {
    1: "ET",
    2: "NET",
    3: "CC",
    4: "ED",
}

# Higher-priority labels are applied last.
# Therefore, ET wins conflicts over NET, CC, and ED.
ENSEMBLE_PRIORITY = (4, 3, 2, 1)

ENSEMBLE_ROOT = REPO_ROOT / "nnUNet_results" / "prediction"
ENSEMBLE_DETAILS_ROOT = ENSEMBLE_ROOT / "ensemble_details"


# ---------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


logger = logging.getLogger("configured_prediction")


# ---------------------------------------------------------------------
# Ground-truth configuration
# ---------------------------------------------------------------------

def get_ground_truth_folder():
    """
    Detect the ground-truth directory from config.py.

    Preferred variable:
        GROUND_TRUTH_FOLDER

    Other recognized names are included for compatibility.
    """

    import config

    possible_names = (
        "GROUND_TRUTH_FOLDER",
        "GROUND_TRUTH_DIR",
        "GT_FOLDER",
        "GT_DIR",
        "LABELS_TS_DIR",
        "LABELS_FOLDER",
        "GROUND_TRUTH_PATH",
    )

    for name in possible_names:
        value = getattr(config, name, None)

        if value:
            path = Path(value).expanduser()

            if not path.is_absolute():
                path = REPO_ROOT / path

            return path.resolve()

    return None


# ---------------------------------------------------------------------
# Arguments
# ---------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(
        description="Run four nnU-Net v2 models and create a union ensemble."
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Folder containing four-channel test NIfTI images.",
    )

    selection = parser.add_mutually_exclusive_group(required=True)

    selection.add_argument("--subject", nargs="+",
                        help="One or more subject IDs")
    selection.add_argument("--subjects", nargs="+",
                        help="Alias for --subject with multiple IDs")

    selection.add_argument(
        "--all",
        action="store_true",
        help="Run all subjects found in the input folder.",
    )

    parser.add_argument(
        "--device",
        choices=("cuda", "cpu", "mps"),
        default="cuda",
    )

    parser.add_argument(
        "--npp",
        type=int,
        default=2,
        help="Number of preprocessing workers.",
    )

    parser.add_argument(
        "--nps",
        type=int,
        default=2,
        help="Number of segmentation export workers.",
    )

    parser.add_argument(
        "--checkpoint",
        default=None,
        help="Override checkpoint filename, e.g. checkpoint_best.pth.",
    )

    parser.add_argument(
        "--model",
        nargs="+",
        choices=EXPECTED_MODELS,
        default=None,
        help=(
            "Optional subset of models. The full four-model ensemble "
            "is built only when all four models are selected and succeed."
        ),
    )

    parser.add_argument(
        "--validate",
        action="store_true",
        help="Evaluate predictions and ensemble against configured ground truth.",
    )

    parser.add_argument(
        "--disable-tta",
        action="store_true",
        help="Disable test-time mirroring.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Check subjects, model paths, and checkpoints without inference.",
    )

    return parser.parse_args()


# ---------------------------------------------------------------------
# Input discovery
# ---------------------------------------------------------------------

def discover_cases(input_dir: Path):
    """
    Discover subjects from the four nnU-Net channel files.

    Expected files:
        SUBJECT_0000.nii.gz
        SUBJECT_0001.nii.gz
        SUBJECT_0002.nii.gz
        SUBJECT_0003.nii.gz
    """

    cases = {}

    for image in sorted(input_dir.glob("*_0000.nii.gz")):
        subject = image.name.replace("_0000.nii.gz", "")

        channel_files = [
            input_dir / f"{subject}_{channel:04d}.nii.gz"
            for channel in range(4)
        ]

        if all(path.exists() for path in channel_files):
            cases[subject] = channel_files
        else:
            missing = [str(p) for p in channel_files if not p.exists()]
            logger.warning(
                "Skipping %s because channels are missing: %s",
                subject,
                missing,
            )

    return cases


def select_cases(cases, args):
    if args.subject:
        requested = [args.subject]

    elif args.subjects:
        requested = args.subjects

    else:
        requested = sorted(cases.keys())

    selected = {}

    for subject in requested:
        if subject not in cases:
            logger.warning("Subject not found or incomplete: %s", subject)
            continue

        selected[subject] = cases[subject]

    if not selected:
        raise RuntimeError("No valid subjects were selected.")

    return selected


# ---------------------------------------------------------------------
# Model configuration
# ---------------------------------------------------------------------

def get_selected_models(args):
    """
    Select exactly the four intended nnU-Net v2 model configurations.
    MedNeXt and any other model entries are excluded.
    """

    selected_keys = set(args.model or EXPECTED_MODELS)

    if selected_keys != set(EXPECTED_MODELS):
        logger.warning(
            "A subset of models was selected. A complete four-model "
            "ensemble will not be generated."
        )

    configured = {}

    for model in MODELS:
        key = model.get("key")

        if key in selected_keys:
            if model.get("enabled", True) is False:
                logger.warning("Model is disabled in config.py: %s", key)
                continue

            if model.get("framework", "nnunetv2").lower() != "nnunetv2":
                logger.warning(
                    "Skipping non-nnUNet-v2 model: %s", key
                )
                continue

            configured[key] = model

    missing = selected_keys - set(configured.keys())

    if missing:
        raise RuntimeError(
            "These requested models are missing, disabled, or not "
            f"configured as nnUNet v2 in config.py: {sorted(missing)}"
        )

    return [configured[key] for key in EXPECTED_MODELS if key in configured]


def resolve_model_dir(model):
    path = Path(model["model_dir"]).expanduser()

    if not path.is_absolute():
        path = REPO_ROOT / path

    return path.resolve()


def get_model_folds(model):
    folds = tuple(model.get("folds", (2,)))
    return folds


def get_model_checkpoint(model, args):
    if args.checkpoint:
        return args.checkpoint

    return model.get("checkpoint", "checkpoint_best.pth")


def get_prediction_folder(model, fold):
    model_dir = resolve_model_dir(model)

    return model_dir / f"fold_{fold}" / "predictions"


def validate_model_files(model, args):
    model_dir = resolve_model_dir(model)
    folds = get_model_folds(model)
    checkpoint = get_model_checkpoint(model, args)

    if not model_dir.exists():
        raise FileNotFoundError(
            f"Model directory does not exist: {model_dir}"
        )

    for fold in folds:
        checkpoint_path = model_dir / f"fold_{fold}" / checkpoint

        if not checkpoint_path.exists():
            raise FileNotFoundError(
                f"Checkpoint not found: {checkpoint_path}"
            )

    # nnU-Net v2 model folders should contain these metadata files.
    for filename in ("dataset.json", "plans.json"):
        metadata_path = model_dir / filename

        if not metadata_path.exists():
            raise FileNotFoundError(
                f"Required nnU-Net metadata file not found: {metadata_path}"
            )

    return model_dir, folds, checkpoint


# ---------------------------------------------------------------------
# nnU-Net v2 inference
# ---------------------------------------------------------------------

def run_nnunetv2(model, cases, args):
    """
    Run nnU-Net v2 inference for one model.

    The model is loaded from its configured model_dir and fold(s).
    Predictions are written to each fold's predictions folder.
    """

    import torch
    from nnunetv2.inference.predict_from_raw_data import nnUNetPredictor

    model_dir, folds, checkpoint = validate_model_files(model, args)

    logger.info("Model: %s", model["key"])
    logger.info("Model directory: %s", model_dir)
    logger.info("Folds: %s", folds)
    logger.info("Checkpoint: %s", checkpoint)

    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is not available.")

    predictor = nnUNetPredictor(
        tile_step_size=0.5,
        use_gaussian=True,
        use_mirroring=not args.disable_tta,
        perform_everything_on_device=(args.device == "cuda"),
        device=torch.device(args.device),
        verbose=False,
        verbose_preprocessing=False,
        allow_tqdm=True,
    )

    predictor.initialize_from_trained_model_folder(
        str(model_dir),
        use_folds=folds,
        checkpoint_name=checkpoint,
    )

    # Each configured fold receives its own prediction folder.
    for fold in folds:
        output_dir = get_prediction_folder(model, fold)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Remove old predictions for the selected subjects.
        # This ensures that a failed inference cannot reuse stale results.
        for subject in cases:
            for suffix in (".nii.gz", ".nii"):
                old_file = output_dir / f"{subject}{suffix}"

                if old_file.exists():
                    old_file.unlink()
                    logger.info("Removed previous prediction: %s", old_file)

        input_file_lists = [
            [str(path) for path in channel_files]
            for channel_files in cases.values()
        ]

        logger.info(
            "Predicting %d subjects with %s, fold %s",
            len(input_file_lists),
            model["key"],
            fold,
        )

        # One predictor call uses the configured fold ensemble.
        # The model output directory is fold-specific for this workflow.
        predictor.predict_from_files(
            input_file_lists,
            str(output_dir),
            save_probabilities=False,
            overwrite=True,
            num_processes_preprocessing=args.npp,
            num_processes_segmentation_export=args.nps,
        )

        # The nnU-Net predictor uses the initialized fold configuration.
        # For the usual one-fold configuration (fold 2), this is the
        # expected output location.

    return True


# ---------------------------------------------------------------------
# NIfTI utilities
# ---------------------------------------------------------------------

def find_prediction_file(prediction_dir: Path, subject: str):
    candidates = (
        prediction_dir / f"{subject}.nii.gz",
        prediction_dir / f"{subject}.nii",
    )

    for candidate in candidates:
        if candidate.exists():
            return candidate

    return None


def load_segmentation(path: Path):
    image = nib.load(str(path))
    array = np.asarray(image.dataobj)

    if array.ndim != 3:
        raise ValueError(
            f"Expected a 3D segmentation, got shape {array.shape}: {path}"
        )

    return image, array


def check_same_geometry(reference_image, other_image, reference_path, other_path):
    if reference_image.shape[:3] != other_image.shape[:3]:
        raise ValueError(
            "Prediction shape mismatch:\n"
            f"  Reference: {reference_path} {reference_image.shape}\n"
            f"  Other:     {other_path} {other_image.shape}"
        )

    if not np.allclose(
        reference_image.affine,
        other_image.affine,
        atol=1e-4,
    ):
        raise ValueError(
            "Prediction affine mismatch; refusing to combine without "
            "explicit resampling:\n"
            f"  Reference: {reference_path}\n"
            f"  Other:     {other_path}"
        )


def save_nifti(array, reference_image, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    header = reference_image.header.copy()
    header.set_data_dtype(np.uint8)

    output_image = nib.Nifti1Image(
        array.astype(np.uint8),
        reference_image.affine,
        header=header,
    )

    output_image.set_qform(
        reference_image.get_qform(),
        code=int(reference_image.header["qform_code"]),
    )
    output_image.set_sform(
        reference_image.get_sform(),
        code=int(reference_image.header["sform_code"]),
    )

    nib.save(output_image, str(output_path))


# ---------------------------------------------------------------------
# Ensemble generation
# ---------------------------------------------------------------------

def build_ensemble_for_subject(subject, model_prediction_files):
    """
    Build four independent class unions and a priority-resolved
    integer labelmap.

    Every class mask is the voxel-wise OR across all four models.
    """

    if len(model_prediction_files) != len(EXPECTED_MODELS):
        raise RuntimeError(
            f"{subject}: expected four model predictions, "
            f"received {len(model_prediction_files)}."
        )

    reference_path = model_prediction_files[0][1]
    reference_image, reference_array = load_segmentation(reference_path)

    class_union = {
        label: np.zeros(reference_array.shape, dtype=bool)
        for label in LABELS
    }

    source_arrays = {}

    for model_key, prediction_path in model_prediction_files:
        image, array = load_segmentation(prediction_path)

        check_same_geometry(
            reference_image,
            image,
            reference_path,
            prediction_path,
        )

        source_arrays[model_key] = array

        for label in LABELS:
            class_union[label] |= (array == label)

    # Count voxels claimed by more than one class union.
    union_stack = np.stack(
        [class_union[label] for label in LABELS],
        axis=0,
    )

    overlap_count = int(
        np.count_nonzero(np.sum(union_stack, axis=0) > 1)
    )

    # Create one mutually exclusive integer segmentation.
    combined = np.zeros(reference_array.shape, dtype=np.uint8)

    # Lower priority first; higher priority overwrites it.
    for label in ENSEMBLE_PRIORITY:
        combined[class_union[label]] = label

    # Save individual binary class unions.
    detail_dir = ENSEMBLE_DETAILS_ROOT / subject
    detail_dir.mkdir(parents=True, exist_ok=True)

    class_files = {}

    for label, label_name in LABELS.items():
        output_path = detail_dir / f"{label_name}_union.nii.gz"

        save_nifti(
            class_union[label].astype(np.uint8),
            reference_image,
            output_path,
        )

        class_files[label_name] = str(output_path)

    # Save the combined labelmap.
    combined_path = ENSEMBLE_ROOT / f"{subject}.nii.gz"

    save_nifti(
        combined,
        reference_image,
        combined_path,
    )

    summary = {
        "subject": subject,
        "combined_prediction": str(combined_path),
        "class_union_files": class_files,
        "source_models": {
            key: str(path)
            for key, path in model_prediction_files
        },
        "priority": [
            LABELS[label] for label in ENSEMBLE_PRIORITY
        ],
        "overlap_voxels_before_priority_resolution": overlap_count,
        "class_union_voxels": {
            LABELS[label]: int(np.count_nonzero(class_union[label]))
            for label in LABELS
        },
        "combined_label_voxels": {
            LABELS[label]: int(np.count_nonzero(combined == label))
            for label in LABELS
        },
    }

    return summary


def build_all_ensembles(selected_cases, models):
    """
    Build an ensemble only if all four model predictions exist
    for that subject.
    """

    all_summaries = []

    for subject in selected_cases:
        model_files = []
        missing = []

        for model in models:
            model_key = model["key"]

            # The workflow currently uses fold 2.
            # If multiple folds are configured, the first configured
            # fold's output is used as the model's saved prediction.
            folds = get_model_folds(model)

            if len(folds) != 1:
                raise RuntimeError(
                    f"{model_key} has multiple folds configured: {folds}. "
                    "This script expects one fold per model for the "
                    "per-model prediction workflow."
                )

            prediction_dir = get_prediction_folder(model, folds[0])
            prediction_file = find_prediction_file(
                prediction_dir,
                subject,
            )

            if prediction_file is None:
                missing.append(model_key)
            else:
                model_files.append((model_key, prediction_file))

        if missing:
            logger.error(
                "Skipping ensemble for %s; missing predictions from: %s",
                subject,
                missing,
            )
            continue

        logger.info("Building four-model ensemble for %s", subject)

        try:
            summary = build_ensemble_for_subject(
                subject,
                model_files,
            )
            all_summaries.append(summary)

            logger.info(
                "Ensemble saved: %s",
                summary["combined_prediction"],
            )

        except Exception:
            logger.exception("Ensemble generation failed for %s", subject)

    summary_path = ENSEMBLE_ROOT / "ensemble_summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)

    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(all_summaries, f, indent=2)

    return all_summaries


# ---------------------------------------------------------------------
# Ground-truth discovery and validation
# ---------------------------------------------------------------------

def find_ground_truth(gt_folder: Path, subject: str):
    """
    Find a matching ground-truth segmentation.
    """

    if gt_folder is None or not gt_folder.exists():
        return None

    candidates = (
        gt_folder / f"{subject}.nii.gz",
        gt_folder / f"{subject}.nii",
        gt_folder / subject / f"{subject}.nii.gz",
        gt_folder / subject / f"{subject}.nii",
    )

    for candidate in candidates:
        if candidate.exists():
            return candidate

    # Also allow a matching file in a nested directory.
    matches = list(gt_folder.rglob(f"{subject}.nii.gz"))

    if matches:
        return matches[0]

    matches = list(gt_folder.rglob(f"{subject}.nii"))

    if matches:
        return matches[0]

    return None


def surface_hd95(prediction_mask, ground_truth_mask, spacing):
    """
    Symmetric 95th-percentile Hausdorff distance in millimetres.

    Both empty:
        0 mm

    Only one empty:
        NaN
    """

    if not prediction_mask.any() and not ground_truth_mask.any():
        return 0.0

    if not prediction_mask.any() or not ground_truth_mask.any():
        return float("nan")

    structure = np.ones((3, 3, 3), dtype=bool)

    pred_surface = prediction_mask & ~binary_erosion(
        prediction_mask,
        structure=structure,
        border_value=0,
    )

    gt_surface = ground_truth_mask & ~binary_erosion(
        ground_truth_mask,
        structure=structure,
        border_value=0,
    )

    distance_to_gt = distance_transform_edt(
        ~gt_surface,
        sampling=spacing,
    )

    distance_to_pred = distance_transform_edt(
        ~pred_surface,
        sampling=spacing,
    )

    distances = np.concatenate(
        (
            distance_to_gt[pred_surface],
            distance_to_pred[gt_surface],
        )
    )

    return float(np.percentile(distances, 95))


def calculate_metrics(prediction_path, gt_path):
    pred_image, pred = load_segmentation(prediction_path)
    gt_image, gt = load_segmentation(gt_path)

    check_same_geometry(
        gt_image,
        pred_image,
        gt_path,
        prediction_path,
    )

    spacing = tuple(float(x) for x in gt_image.header.get_zooms()[:3])

    results = {}

    for label, label_name in LABELS.items():
        pred_mask = pred == label
        gt_mask = gt == label

        tp = int(np.count_nonzero(pred_mask & gt_mask))
        fp = int(np.count_nonzero(pred_mask & ~gt_mask))
        fn = int(np.count_nonzero(~pred_mask & gt_mask))
        tn = int(np.count_nonzero(~pred_mask & ~gt_mask))

        dice_denominator = (2 * tp) + fp + fn
        iou_denominator = tp + fp + fn

        dice = (
            1.0 if dice_denominator == 0
            else (2.0 * tp) / dice_denominator
        )

        iou = (
            1.0 if iou_denominator == 0
            else tp / iou_denominator
        )

        precision = (
            1.0 if (tp + fp) == 0 and (tp + fn) == 0
            else 0.0 if (tp + fp) == 0
            else tp / (tp + fp)
        )

        recall = (
            1.0 if (tp + fn) == 0
            else tp / (tp + fn)
        )

        specificity = (
            1.0 if (tn + fp) == 0
            else tn / (tn + fp)
        )

        hd95 = surface_hd95(
            pred_mask,
            gt_mask,
            spacing,
        )

        results[label_name] = {
            "dice": float(dice),
            "iou": float(iou),
            "precision": float(precision),
            "recall": float(recall),
            "specificity": float(specificity),
            "hd95_mm": hd95,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "prediction_voxels": int(np.count_nonzero(pred_mask)),
            "ground_truth_voxels": int(np.count_nonzero(gt_mask)),
        }

    return results


def validate_predictions(selected_cases, models, ensemble_summaries, gt_folder):
    """
    Evaluate individual model predictions and the ensemble.

    Results are generated only for subjects with a matching GT file.
    """

    if gt_folder is None:
        logger.warning(
            "--validate was specified, but no recognized ground-truth "
            "folder variable was found in config.py."
        )
        return []

    if not gt_folder.exists():
        logger.warning(
            "Ground-truth folder does not exist: %s", gt_folder
        )
        return []

    logger.info("Ground truth directory: %s", gt_folder)

    ensemble_by_subject = {
        item["subject"]: item
        for item in ensemble_summaries
    }

    records = []

    for subject in selected_cases:
        gt_path = find_ground_truth(gt_folder, subject)

        if gt_path is None:
            logger.warning(
                "No ground truth found for %s; skipping validation.",
                subject,
            )
            continue

        logger.info("Validating subject: %s", subject)

        sources = []

        # Individual model predictions.
        for model in models:
            folds = get_model_folds(model)

            if len(folds) != 1:
                continue

            prediction_dir = get_prediction_folder(model, folds[0])
            prediction_file = find_prediction_file(
                prediction_dir,
                subject,
            )

            if prediction_file is not None:
                sources.append(
                    (model["key"], prediction_file)
                )

        # Ensemble prediction.
        ensemble_item = ensemble_by_subject.get(subject)

        if ensemble_item:
            ensemble_path = Path(
                ensemble_item["combined_prediction"]
            )

            if ensemble_path.exists():
                sources.append(("four_model_union_ensemble", ensemble_path))

        for source_name, prediction_path in sources:
            try:
                metrics = calculate_metrics(
                    prediction_path,
                    gt_path,
                )

                for label_name, values in metrics.items():
                    records.append({
                        "subject": subject,
                        "source": source_name,
                        "label": label_name,
                        **values,
                        "prediction_file": str(prediction_path),
                        "ground_truth_file": str(gt_path),
                    })

            except Exception as exc:
                logger.exception(
                    "Validation failed for %s / %s: %s",
                    subject,
                    source_name,
                    exc,
                )

    return records


def save_validation_results(records):
    if not records:
        logger.warning("No validation results to save.")
        return

    output_dir = ENSEMBLE_ROOT / "validation"
    output_dir.mkdir(parents=True, exist_ok=True)

    json_path = output_dir / "validation_results.json"
    csv_path = output_dir / "validation_results.csv"

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, allow_nan=True)

    fieldnames = list(records[0].keys())

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    logger.info("Validation JSON: %s", json_path)
    logger.info("Validation CSV:  %s", csv_path)


# =============================================================================
# UNIFIED ONE-COMMAND WORKFLOW
# =============================================================================
# The orchestration code below intentionally delegates actual nnU-Net inference
# to predict_multimodels.py and predict_et_model.py, and ensemble construction
# to predict_ensemble.py. This preserves one-place configuration and avoids
# duplicate inference implementations.

import subprocess


def parse_unified_args():
    import config

    multimodal_choices = tuple(
        model["key"] for model in config.MODELS
        if model.get("enabled", True)
        and model.get("framework", "nnunetv2").lower() == "nnunetv2"
    )
    et_choices = tuple(
        model["key"] for model in getattr(config, "ET_MODELS", [])
        if model.get("enabled", True)
    )

    parser = argparse.ArgumentParser(
        description="Run required predictions and build a class-specific ensemble in one command.",
    )
    parser.add_argument("--input", type=Path, default=None)

    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subject", nargs="+",
                        help="One or more subject IDs")
    selection.add_argument("--subjects", nargs="+",
                        help="Alias for --subject with multiple IDs")
    selection.add_argument("--all", action="store_true")

    parser.add_argument("--model", action="append", choices=multimodal_choices, default=[],
                        help="Four-sequence nnU-Net model; repeat to select multiple. Default: all.")
    parser.add_argument("--et-model", action="append", choices=et_choices, default=[],
                        help="T1c-only ET model; repeat to select multiple. Default: all.")

    parser.add_argument("--run-et", action="store_true", dest="run_et", default=True,
                        help="Run T1c-only ET prediction (enabled by default).")
    parser.add_argument("--no-et", action="store_false", dest="run_et",
                        help="Skip dedicated T1c-only ET prediction.")

    parser.add_argument("--ensemble-only", action="store_true",
                        help="Skip inference and reuse existing prediction files.")
    parser.add_argument("--recompute", action="store_true",
                        help="Re-run selected models even when predictions already exist.")

    parser.add_argument("--rule", choices=("union", "majority"), default="union")
    parser.add_argument("--et-rule", choices=("union", "majority"))
    parser.add_argument("--net-rule", choices=("union", "majority"))
    parser.add_argument("--cc-rule", choices=("union", "majority"))
    parser.add_argument("--ed-rule", choices=("union", "majority"))

    parser.add_argument("--et-ensemble-model", action="append")
    parser.add_argument("--net-ensemble-model", action="append")
    parser.add_argument("--cc-ensemble-model", action="append")
    parser.add_argument("--ed-ensemble-model", action="append")

    parser.add_argument("--device", choices=("cuda", "cpu", "mps"), default="cuda")
    parser.add_argument("--npp", type=int, default=2)
    parser.add_argument("--nps", type=int, default=2)
    parser.add_argument("--disable-tta", action="store_true")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--no-overlay", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def normalize_unified_subject(subject):
    subject = subject.removesuffix(".nii.gz")
    if subject.startswith("BraTSPED_"):
        suffix = subject.removeprefix("BraTSPED_")
        if suffix.isdigit():
            return f"BraTSPED_{int(suffix):05d}"
    return subject


def resolve_unified_model_dir(model):
    path = Path(model["model_dir"])
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path.resolve()


def prediction_exists(model, subject):
    model_dir = resolve_unified_model_dir(model)
    folds = tuple(model.get("folds", (2,)))
    if len(folds) != 1:
        return False
    prediction_dir = model_dir / f"fold_{folds[0]}" / "predictions"
    return (prediction_dir / f"{subject}.nii.gz").is_file() or (prediction_dir / f"{subject}.nii").is_file()


def run_helper_script(script_name, arguments):
    command = [str(sys.executable), str(REPO_ROOT / script_name), *arguments]
    logger.info("Running: %s", " ".join(command))
    result = subprocess.run(command, cwd=str(REPO_ROOT), check=False)
    if result.returncode != 0:
        raise RuntimeError(f"{script_name} failed with exit code {result.returncode}")


def build_selection_arguments(args):
    if args.subject:
        subjects = [normalize_unified_subject(subject) for subject in args.subject]
        if len(subjects) == 1:
            return ["--subject", subjects[0]]
        return ["--subjects", *subjects]
    if args.subjects:
        subjects = [normalize_unified_subject(subject) for subject in args.subjects]
        return ["--subjects", *subjects]
    return ["--all"]


def unified_main():
    setup_logging()
    args = parse_unified_args()

    import config

    subject_args = build_selection_arguments(args)

    if args.input is not None:
        input_args = ["--input", str(args.input.expanduser().resolve())]
    else:
        input_args = []

    multimodal_models = [
        model for model in config.MODELS
        if model.get("enabled", True)
        and model.get("framework", "nnunetv2").lower() == "nnunetv2"
        and (not args.model or model["key"] in set(args.model))
    ]
    et_models = [
        model for model in getattr(config, "ET_MODELS", [])
        if model.get("enabled", True)
        and (not args.et_model or model["key"] in set(args.et_model))
    ]

    logger.info("=" * 75)
    logger.info("ONE-COMMAND CLASS-SPECIFIC ENSEMBLE WORKFLOW")
    logger.info("Subjects: %s", subject_args)
    logger.info("Four-sequence models: %s", [model["key"] for model in multimodal_models])
    logger.info("ET models: %s", [model["key"] for model in et_models] if args.run_et else [])

    if args.dry_run:
        logger.info("Dry run completed; no inference or ensemble files will be written.")
        return

    if not args.ensemble_only:
        # Run a multimodal model only when its saved subject prediction is absent,
        # unless --recompute explicitly requests inference again.
        needed_models = []
        subjects = []
        if args.subject:
            subjects = [normalize_unified_subject(args.subject)]
        elif args.subjects:
            subjects = [normalize_unified_subject(subject) for subject in args.subjects]
        else:
            input_dir = Path(config.INPUT_SUBFOLDER)
            if not input_dir.is_absolute():
                input_dir = REPO_ROOT / input_dir
            subjects = sorted({
                path.name.removesuffix("_0000.nii.gz")
                for path in input_dir.glob("*_0000.nii.gz")
            })

        for model in multimodal_models:
            missing_for_subjects = [
                subject for subject in subjects
                if args.recompute or not prediction_exists(model, subject)
            ]
            if missing_for_subjects:
                needed_models.append(model["key"])

        if needed_models:
            arguments = [*subject_args, *input_args,
                         "--device", args.device,
                         "--npp", str(args.npp), "--nps", str(args.nps)]
            for model_key in needed_models:
                arguments.extend(["--model", model_key])
            if args.disable_tta:
                arguments.append("--disable-tta")
            run_helper_script("predict_multimodels.py", arguments)
        else:
            logger.info("All required four-sequence predictions already exist; skipping inference.")

        # T1c-only ET inference is optional because some NET/CC/ED-only experiments
        # do not need a dedicated ET model.
        if args.run_et:
            for model in et_models:
                missing_for_subjects = [
                    subject for subject in subjects
                    if args.recompute or not prediction_exists(model, subject)
                ]
                if missing_for_subjects:
                    arguments = [*subject_args, *input_args,
                                 "--device", args.device,
                                 "--npp", str(args.npp), "--nps", str(args.nps),
                                 "--model", model["key"]]
                    if args.disable_tta:
                        arguments.append("--disable-tta")
                    if args.no_overlay:
                        arguments.append("--no-overlay")
                    run_helper_script("predict_et_model.py", arguments)
                else:
                    logger.info("ET prediction already exists for %s; skipping.", model["key"])

    ensemble_arguments = [*subject_args, *input_args,
                          "--rule", args.rule]

    for option, value in (
        ("--et-rule", args.et_rule), ("--net-rule", args.net_rule),
        ("--cc-rule", args.cc_rule), ("--ed-rule", args.ed_rule),
    ):
        if value:
            ensemble_arguments.extend([option, value])

    for option, values in (
        ("--et-model", args.et_ensemble_model),
        ("--net-model", args.net_ensemble_model),
        ("--cc-model", args.cc_ensemble_model),
        ("--ed-model", args.ed_ensemble_model),
    ):
        for value in values or []:
            ensemble_arguments.extend([option, value])

    if args.validate:
        ensemble_arguments.append("--validate")
    if args.no_overlay:
        ensemble_arguments.append("--no-overlay")

    run_helper_script("predict_ensemble.py", ensemble_arguments)
    logger.info("=" * 75)
    logger.info("UNIFIED WORKFLOW COMPLETED")


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

def main():
    setup_logging()
    args = parse_args()

    input_dir = Path(args.input).expanduser().resolve()

    if not input_dir.exists():
        raise FileNotFoundError(
            f"Input folder does not exist: {input_dir}"
        )

    ENSEMBLE_ROOT.mkdir(parents=True, exist_ok=True)
    ENSEMBLE_DETAILS_ROOT.mkdir(parents=True, exist_ok=True)

    logger.info("=" * 75)
    logger.info("FOUR-MODEL nnU-Net v2 PREDICTION")
    logger.info("=" * 75)
    logger.info("Dataset: %s", DATASET_NAME)
    logger.info("Input: %s", input_dir)
    logger.info("Device: %s", args.device)
    logger.info("Validation requested: %s", args.validate)

    cases = discover_cases(input_dir)
    selected_cases = select_cases(cases, args)

    logger.info("Selected subjects: %s", list(selected_cases.keys()))

    models = get_selected_models(args)

    logger.info(
        "Models selected: %s",
        [model["key"] for model in models],
    )

    if args.dry_run:
        logger.info("DRY RUN: checking model directories and checkpoints.")

        for model in models:
            model_dir, folds, checkpoint = validate_model_files(
                model,
                args,
            )

            logger.info(
                "OK: %s | %s | folds=%s | checkpoint=%s",
                model["key"],
                model_dir,
                folds,
                checkpoint,
            )

        logger.info("Dry run completed.")
        return

    # -------------------------------------------------------------
    # Stage 1: individual model inference
    # -------------------------------------------------------------

    model_status = {}

    for model in models:
        model_key = model["key"]

        try:
            run_nnunetv2(
                model,
                selected_cases,
                args,
            )

            model_status[model_key] = "SUCCESS"

        except Exception as exc:
            model_status[model_key] = f"FAILED: {exc}"

            logger.error(
                "Model failed: %s",
                model_key,
            )
            logger.error(traceback.format_exc())

            # Continue with the remaining models.
            continue

    # -------------------------------------------------------------
    # Stage 2: verify individual predictions
    # -------------------------------------------------------------

    prediction_status = {}

    for subject in selected_cases:
        prediction_status[subject] = {}

        for model in models:
            model_key = model["key"]
            folds = get_model_folds(model)

            if len(folds) != 1:
                prediction_status[subject][model_key] = (
                    "UNSUPPORTED_MULTIPLE_FOLDS"
                )
                continue

            prediction_dir = get_prediction_folder(model, folds[0])
            prediction_file = find_prediction_file(
                prediction_dir,
                subject,
            )

            prediction_status[subject][model_key] = (
                str(prediction_file)
                if prediction_file
                else "MISSING"
            )

    # -------------------------------------------------------------
    # Stage 3: four-model union ensemble
    # -------------------------------------------------------------

    full_model_set_selected = (
        set(model["key"] for model in models)
        == set(EXPECTED_MODELS)
    )

    ensemble_summaries = []

    if full_model_set_selected:
        expected_keys = set(EXPECTED_MODELS)
        successful_keys = {
            key
            for key, status in model_status.items()
            if status == "SUCCESS"
        }

        if successful_keys == expected_keys:
            logger.info(
                "All four models completed successfully. "
                "Building ensemble."
            )

            ensemble_summaries = build_all_ensembles(
                selected_cases,
                models,
            )
        else:
            failed_models = expected_keys - successful_keys

            logger.error(
                "Ensemble generation skipped. "
                "The following models did not complete successfully: %s",
                sorted(failed_models),
            )
    else:
        logger.warning(
            "Ensemble skipped because all four models were not selected."
        )

    # -------------------------------------------------------------
    # Stage 4: optional ground-truth validation
    # -------------------------------------------------------------

    validation_records = []

    if args.validate:
        gt_folder = get_ground_truth_folder()

        validation_records = validate_predictions(
            selected_cases,
            models,
            ensemble_summaries,
            gt_folder,
        )

        save_validation_results(validation_records)

    # -------------------------------------------------------------
    # Stage 5: save run summary
    # -------------------------------------------------------------

    run_summary = {
        "timestamp": datetime.now().isoformat(),
        "dataset": DATASET_NAME,
        "input_folder": str(input_dir),
        "device": args.device,
        "subjects": list(selected_cases.keys()),
        "models": model_status,
        "individual_prediction_status": prediction_status,
        "ensemble_folder": str(ENSEMBLE_ROOT),
        "ensemble_subjects": [
            item["subject"] for item in ensemble_summaries
        ],
        "validation_requested": args.validate,
        "validation_record_count": len(validation_records),
    }

    summary_path = (
        REPO_ROOT
        / "nnUNet_results"
        / DATASET_NAME
        / "batch_prediction_summary.json"
    )

    summary_path.parent.mkdir(parents=True, exist_ok=True)

    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(run_summary, f, indent=2)

    logger.info("=" * 75)
    logger.info("PREDICTION WORKFLOW COMPLETED")
    logger.info("=" * 75)

    for model_key, status in model_status.items():
        logger.info("%-25s %s", model_key, status)

    logger.info(
        "Ensembles generated: %d / %d",
        len(ensemble_summaries),
        len(selected_cases),
    )

    if args.validate:
        logger.info(
            "Validation records generated: %d",
            len(validation_records),
        )

    logger.info("Run summary: %s", summary_path)
    logger.info("Ensemble output: %s", ENSEMBLE_ROOT)


if __name__ == "__main__":
    unified_main()
