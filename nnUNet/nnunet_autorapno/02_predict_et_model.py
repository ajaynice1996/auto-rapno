#!/usr/bin/env python3
"""
Predict enhancing tumor (ET) with nnU-Net v2 models trained on only T1c.

The ET model is configured separately from the four-class models.  Its input
is the T1c channel (the _0001 file) from the normal four-channel BraTS folder.

Outputs:
    <model_dir>/fold_<fold>/predictions/<subject>.nii.gz
    <model_dir>/fold_<fold>/qc_overlays/<subject>_et_overlay.png

Example:
    python predict_et_model.py --subject BraTSPED_00003 --device cuda

The input folder defaults to the project’s configured imagesTs directory.
The saved segmentation is binary: 0 = background, 1 = ET.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
import traceback
from datetime import datetime
from pathlib import Path

import nibabel as nib
import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


logger = logging.getLogger("et_prediction")


# =============================================================================
# COMMAND-LINE OPTIONS
# =============================================================================

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run nnU-Net v2 ET-only models using T1c (_0001) input.",
    )
    parser.add_argument(
        "--input", type=Path, default=None,
        help=(
            "Folder containing CASE_0000.nii.gz through CASE_0003.nii.gz. "
            "Defaults to INPUT_SUBFOLDER in config.py."
        ),
    )

    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subject", help="One subject ID.")
    selection.add_argument("--subjects", nargs="+", help="Two or more subject IDs.")
    selection.add_argument("--all", action="store_true", help="Predict every complete subject.")

    parser.add_argument("--device", choices=("cuda", "cpu", "mps"), default="cuda")
    parser.add_argument("--npp", type=int, default=2, help="Preprocessing worker count.")
    parser.add_argument("--nps", type=int, default=2, help="Segmentation export worker count.")
    parser.add_argument("--checkpoint", help="Checkpoint filename override, for example checkpoint_best.pth.")
    parser.add_argument("--model", action="append", default=[], help="ET model key; repeat to select more than one.")
    parser.add_argument("--disable-tta", action="store_true", help="Disable nnU-Net test-time mirroring.")
    parser.add_argument("--dry-run", action="store_true", help="Validate paths and checkpoints without inference.")
    parser.add_argument("--validate", action="store_true", help="Calculate ET Dice/IoU/HD95 against ground truth.")
    parser.add_argument("--no-overlay", action="store_true", help="Skip PNG verification overlays.")

    return parser.parse_args()


# =============================================================================
# SUBJECT DISCOVERY
# =============================================================================

def discover_cases(input_dir: Path) -> dict[str, dict[str, Path]]:
    """Find complete four-channel cases. ET inference uses channel 0001 only."""
    cases: dict[str, dict[str, Path]] = {}

    for channel in range(4):
        suffix = f"_{channel:04d}.nii.gz"
        for path in input_dir.glob(f"*{suffix}"):
            subject = path.name.removesuffix(suffix)
            cases.setdefault(subject, {})[f"{channel:04d}"] = path.resolve()

    complete: dict[str, dict[str, Path]] = {}
    for subject, channels in sorted(cases.items()):
        missing = [f"{channel:04d}" for channel in range(4) if f"{channel:04d}" not in channels]
        if missing:
            logger.warning("Skipping %s: missing T1c/channel files %s", subject, missing)
        else:
            complete[subject] = channels

    return complete


def normalize_subject_id(subject: str) -> str:
    """Expand BraTSPED_0003 to BraTSPED_00003 while preserving normal IDs."""
    subject = subject.removesuffix(".nii.gz")
    if subject.startswith("BraTSPED_"):
        suffix = subject.removeprefix("BraTSPED_")
        if suffix.isdigit():
            return f"BraTSPED_{int(suffix):05d}"
    return subject


def select_cases(cases: dict[str, dict[str, Path]], args: argparse.Namespace) -> dict[str, dict[str, Path]]:
    if args.subject:
        requested = [args.subject]
    elif args.subjects:
        requested = args.subjects
    else:
        requested = sorted(cases)

    selected: dict[str, dict[str, Path]] = {}
    for subject in requested:
        subject = normalize_subject_id(subject)
        if subject not in cases:
            logger.warning("Subject not found or incomplete: %s", subject)
            continue
        selected[subject] = cases[subject]

    if not selected:
        raise RuntimeError("No valid subjects were selected.")

    return selected


# =============================================================================
# ET MODEL CONFIGURATION
# =============================================================================

def get_et_models(args: argparse.Namespace) -> list[dict]:
    """Load ET-only models from ET_MODELS in config.py."""
    import config

    available = {
        model["key"]: model
        for model in getattr(config, "ET_MODELS", [])
        if model.get("enabled", True)
    }

    if not available:
        raise RuntimeError("No enabled ET-only models found in config.py -> ET_MODELS.")

    requested = set(args.model) if args.model else set(available)
    unknown = requested - set(available)
    if unknown:
        raise RuntimeError(f"Unknown or disabled ET model key(s): {sorted(unknown)}")

    return [available[key] for key in available if key in requested]


def resolve_model_dir(model: dict) -> Path:
    path = Path(model["model_dir"])
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path.resolve()


def validate_model_files(model: dict, args: argparse.Namespace) -> tuple[Path, tuple[int, ...], str]:
    model_dir = resolve_model_dir(model)
    folds = tuple(model.get("folds", (2,)))
    checkpoint = args.checkpoint or model.get("checkpoint", "checkpoint_best.pth")

    if not model_dir.is_dir():
        raise FileNotFoundError(f"ET model directory not found: {model_dir}")

    for filename in ("dataset.json", "plans.json"):
        path = model_dir / filename
        if not path.is_file():
            raise FileNotFoundError(f"Required model file not found: {path}")

    for fold in folds:
        checkpoint_path = model_dir / f"fold_{fold}" / checkpoint
        if not checkpoint_path.is_file():
            raise FileNotFoundError(f"ET checkpoint not found: {checkpoint_path}")

    return model_dir, folds, checkpoint


# =============================================================================
# NNUNET V2 INFERENCE - T1C ONLY
# =============================================================================

def run_et_inference(model: dict, cases: dict[str, dict[str, Path]], args: argparse.Namespace) -> bool:
    """Run nnU-Net v2 using only CASE_0001.nii.gz (T1c)."""
    import torch
    from nnunetv2.inference.predict_from_raw_data import nnUNetPredictor

    model_dir, folds, checkpoint = validate_model_files(model, args)
    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but is not available.")

    logger.info("ET model: %s", model["key"])
    logger.info("Model directory: %s", model_dir)
    logger.info("Input modality: T1c (_0001)")
    logger.info("Folds: %s", folds)
    logger.info("Checkpoint: %s", checkpoint)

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

    for fold in folds:
        output_dir = model_dir / f"fold_{fold}" / "predictions"
        output_dir.mkdir(parents=True, exist_ok=True)

        for subject in cases:
            for suffix in (".nii.gz", ".nii"):
                stale = output_dir / f"{subject}{suffix}"
                if stale.exists():
                    stale.unlink()
                    logger.info("Removed stale ET prediction: %s", stale)

        # One channel is intentional: the ET model's dataset.json declares
        # channel_names={"0": "t1c"}, and channel 0001 is T1c in BraTS.
        input_file_lists = [[str(channels["0001"])] for channels in cases.values()]

        predictor.predict_from_files(
            input_file_lists,
            str(output_dir),
            save_probabilities=False,
            overwrite=True,
            num_processes_preprocessing=args.npp,
            num_processes_segmentation_export=args.nps,
        )

    return True


# =============================================================================
# NIFTI UTILITIES AND QC OVERLAY GENERATION
# =============================================================================

def load_nifti(path: Path):
    image = nib.load(str(path))
    array = np.asarray(image.dataobj)
    if array.ndim != 3:
        raise ValueError(f"Expected 3D NIfTI, got {array.shape}: {path}")
    return image, array


def save_binary_nifti(array: np.ndarray, reference_image, output_path: Path) -> None:
    """Normalize nnUNet output to uint8 and ensure label 1 means ET."""
    binary = np.asarray(array != 0, dtype=np.uint8)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    header = reference_image.header.copy()
    header.set_data_dtype(np.uint8)
    image = nib.Nifti1Image(binary, reference_image.affine, header=header)
    image.set_qform(reference_image.get_qform(), code=int(reference_image.header["qform_code"]))
    image.set_sform(reference_image.get_sform(), code=int(reference_image.header["sform_code"]))
    nib.save(image, str(output_path))


def robust_normalize(array: np.ndarray) -> np.ndarray:
    values = array[array != 0]
    if values.size:
        low, high = np.percentile(values, (1, 99))
    else:
        low, high = float(array.min()), float(array.max())
    if high <= low:
        low, high = float(array.min()), float(array.max())
    if high <= low:
        return np.zeros_like(array, dtype=np.float32)
    normalized = (array - low) / (high - low)
    return np.clip(normalized, 0, 1).astype(np.float32)

def make_overlay(
    subject: str,
    t1c_path: Path,
    prediction_path: Path,
    output_path: Path,
    dice_score: float | None = None,
) -> dict:
    """Create a 2-row, 3-view T1c QC image in closest-canonical orientation."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("matplotlib is required for PNG verification overlays") from exc

    # Canonicalization ensures the displayed axes correspond consistently to:
    # axis 0 = sagittal, axis 1 = coronal, axis 2 = axial.
    t1c_image = nib.as_closest_canonical(nib.load(str(t1c_path)))
    pred_image = nib.as_closest_canonical(nib.load(str(prediction_path)))
    t1c = np.asarray(t1c_image.get_fdata(dtype=np.float32))
    pred = np.asarray(pred_image.dataobj)

    if t1c.shape != pred.shape:
        raise ValueError(
            f"Geometry mismatch for {subject}: T1c={t1c.shape}, prediction={pred.shape}"
        )
    if not np.allclose(t1c_image.affine, pred_image.affine, atol=1e-4):
        raise ValueError(f"Affine mismatch for {subject}; refusing to draw a misleading overlay.")

    binary = pred != 0
    t1c_norm = robust_normalize(t1c)

    if binary.any():
        coordinates = np.argwhere(binary)
        sagittal = int(np.rint(coordinates[:, 0].mean()))
        coronal = int(np.rint(coordinates[:, 1].mean()))
        axial = int(np.rint(coordinates[:, 2].mean()))
    else:
        sagittal = t1c.shape[0] // 2
        coronal = t1c.shape[1] // 2
        axial = t1c.shape[2] // 2

    views = (
        ("Axial", t1c_norm[:, :, axial], binary[:, :, axial], axial),
        ("Coronal", t1c_norm[:, coronal, :], binary[:, coronal, :], coronal),
        ("Sagittal", t1c_norm[sagittal, :, :], binary[sagittal, :, :], sagittal),
    )

    fig, axes = plt.subplots(2, 3, figsize=(15, 9), dpi=150)

    if dice_score is None:
        title = f"{subject} — T1c ET segmentation verification"
    else:
        title = f"{subject} — T1c ET segmentation — Dice: {dice_score:.4f}"
    fig.suptitle(title, fontsize=15)

    for column, (view_name, image_slice, mask_slice, slice_number) in enumerate(views):
        image_display = np.rot90(image_slice)
        mask_display = np.rot90(mask_slice)

        # Top row: T1c MRI without segmentation.
        axes[0, column].imshow(
            image_display,
            cmap="gray",
            origin="upper",
            vmin=0,
            vmax=1,
            interpolation="nearest",
        )
        axes[0, column].set_title(f"{view_name} | Slice {slice_number} | T1c", fontsize=10)
        axes[0, column].axis("off")

        # Bottom row: T1c MRI with the ET prediction overlay.
        axes[1, column].imshow(
            image_display,
            cmap="gray",
            origin="upper",
            vmin=0,
            vmax=1,
            interpolation="nearest",
        )
        red = np.ma.masked_where(~mask_display, np.ones(mask_display.shape))
        axes[1, column].imshow(
            red,
            cmap="autumn",
            origin="upper",
            alpha=0.65,
            interpolation="nearest",
        )
        axes[1, column].set_title(f"{view_name} | ET overlay", fontsize=10)
        axes[1, column].axis("off")

    fig.text(0.01, 0.67, "T1c only", rotation="vertical", fontsize=11, va="center")
    fig.text(0.01, 0.27, "T1c + ET", rotation="vertical", fontsize=11, va="center")
    fig.tight_layout(rect=(0.025, 0.02, 1, 0.95))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    return {
        "subject": subject,
        "prediction_voxels": int(binary.sum()),
        "overlay_png": str(output_path),
        "dice_score": dice_score,
    }


# =============================================================================
# OPTIONAL ET VALIDATION
# =============================================================================

def surface_hd95(prediction: np.ndarray, ground_truth: np.ndarray, spacing: tuple) -> float:
    if not prediction.any() and not ground_truth.any():
        return 0.0
    if not prediction.any() or not ground_truth.any():
        return float("nan")

    from scipy.ndimage import binary_erosion, distance_transform_edt

    structure = np.ones((3, 3, 3), dtype=bool)
    pred_surface = prediction & ~binary_erosion(prediction, structure=structure, border_value=0)
    gt_surface = ground_truth & ~binary_erosion(ground_truth, structure=structure, border_value=0)

    distance_to_gt = distance_transform_edt(~gt_surface, sampling=spacing)
    distance_to_pred = distance_transform_edt(~pred_surface, sampling=spacing)
    distances = np.concatenate((distance_to_gt[pred_surface], distance_to_pred[gt_surface]))
    return float(np.percentile(distances, 95))


def find_ground_truth(subject: str, gt_folder: Path) -> Path | None:
    candidates = (
        gt_folder / f"{subject}.nii.gz",
        gt_folder / f"{subject}.nii",
        gt_folder / subject / f"{subject}.nii.gz",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate

    matches = list(gt_folder.rglob(f"{subject}.nii.gz"))
    return matches[0] if matches else None


def calculate_et_metrics(prediction_path: Path, gt_path: Path) -> dict:
    pred_image, pred = load_nifti(prediction_path)
    gt_image, gt = load_nifti(gt_path)

    if pred.shape != gt.shape:
        raise ValueError(f"Shape mismatch: prediction={pred.shape}, ground_truth={gt.shape}")
    if not np.allclose(pred_image.affine, gt_image.affine, atol=1e-4):
        raise ValueError("Prediction and ground truth affine matrices differ.")

    pred_mask = pred != 0
    gt_mask = gt == 1
    tp = int(np.count_nonzero(pred_mask & gt_mask))
    fp = int(np.count_nonzero(pred_mask & ~gt_mask))
    fn = int(np.count_nonzero(~pred_mask & gt_mask))

    dice_denominator = (2 * tp) + fp + fn
    iou_denominator = tp + fp + fn
    dice = 1.0 if dice_denominator == 0 else (2.0 * tp) / dice_denominator
    iou = 1.0 if iou_denominator == 0 else tp / iou_denominator
    spacing = tuple(float(value) for value in gt_image.header.get_zooms()[:3])

    return {
        "dice": float(dice),
        "iou": float(iou),
        "hd95_mm": surface_hd95(pred_mask, gt_mask, spacing),
        "tp": tp,
        "fp": fp,
        "fn": fn,
    }


# =============================================================================
# MAIN PIPELINE
# =============================================================================

def main() -> None:
    setup_logging()
    args = parse_args()

    import config

    if args.input is not None:
        input_dir = args.input.expanduser()
    else:
        input_dir = Path(config.INPUT_SUBFOLDER)
    if not input_dir.is_absolute():
        input_dir = REPO_ROOT / input_dir
    input_dir = input_dir.resolve()

    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input folder does not exist: {input_dir}")

    cases = discover_cases(input_dir)
    selected_cases = select_cases(cases, args)
    models = get_et_models(args)

    logger.info("=" * 75)
    logger.info("T1C-ONLY ET PREDICTION")
    logger.info("=" * 75)
    logger.info("Input: %s", input_dir)
    logger.info("Subjects: %s", list(selected_cases))
    logger.info("Models: %s", [model["key"] for model in models])

    if args.dry_run:
        for model in models:
            model_dir, folds, checkpoint = validate_model_files(model, args)
            logger.info("OK: %s | %s | folds=%s | checkpoint=%s", model["key"], model_dir, folds, checkpoint)
        logger.info("Dry run completed.")
        return

    model_status: dict[str, str] = {}

    # -------------------------------------------------------------------------
    # Stage 1: nnU-Net v2 inference for each ET-only model
    # -------------------------------------------------------------------------
    for model in models:
        try:
            run_et_inference(model, selected_cases, args)
            model_status[model["key"]] = "SUCCESS"
        except Exception as exc:
            model_status[model["key"]] = f"FAILED: {exc}"
            logger.error("ET model failed: %s", model["key"])
            logger.error(traceback.format_exc())

    # -------------------------------------------------------------------------
    # Stage 2: normalize predictions and create verification PNG overlays
    # -------------------------------------------------------------------------
    overlay_records: list[dict] = []
    validation_records: list[dict] = []

    import config
    gt_folder = Path(config.GROUND_TRUTH_FOLDER)
    if not gt_folder.is_absolute():
        gt_folder = (REPO_ROOT / gt_folder).resolve()

    for model in models:
        key = model["key"]
        if model_status.get(key, "").startswith("FAILED"):
            continue

        model_dir, folds, _ = validate_model_files(model, args)
        if len(folds) != 1:
            logger.error("%s: this workflow expects exactly one configured fold.", key)
            continue

        prediction_dir = model_dir / f"fold_{folds[0]}" / "predictions"
        qc_dir = model_dir / f"fold_{folds[0]}" / "qc_overlays"

        for subject, channels in selected_cases.items():
            prediction_path = prediction_dir / f"{subject}.nii.gz"
            if not prediction_path.is_file():
                prediction_path = prediction_dir / f"{subject}.nii"
            if not prediction_path.is_file():
                logger.error("Missing ET prediction: %s", subject)
                continue

            image, prediction = load_nifti(prediction_path)
            save_binary_nifti(prediction, image, prediction_dir / f"{subject}.nii.gz")

            # Find ground truth once so Dice can be printed on the QC overlay,
            # even when --validate is not requested.
            gt_path = find_ground_truth(subject, gt_folder)
            dice_score = None
            metrics = None

            if gt_path is not None:
                try:
                    metrics = calculate_et_metrics(
                        prediction_dir / f"{subject}.nii.gz",
                        gt_path,
                    )
                    dice_score = metrics["dice"]
                except Exception as exc:
                    logger.exception("ET metrics failed for %s: %s", subject, exc)

            if not args.no_overlay:
                try:
                    record = make_overlay(
                        subject,
                        channels["0001"],
                        prediction_dir / f"{subject}.nii.gz",
                        qc_dir / f"{subject}_et_overlay.png",
                        dice_score=dice_score,
                    )
                    record["model"] = key
                    overlay_records.append(record)
                except Exception as exc:
                    logger.exception("QC overlay failed for %s: %s", subject, exc)

            if args.validate:
                if gt_path is None:
                    logger.warning("No ground truth found for %s", subject)
                elif metrics is not None:
                    validation_records.append({
                        "subject": subject,
                        "model": key,
                        **metrics,
                        "prediction_file": str(prediction_dir / f"{subject}.nii.gz"),
                        "ground_truth_file": str(gt_path),
                    })

    # -------------------------------------------------------------------------
    # Stage 3: save run summary and optional validation CSV/JSON
    # -------------------------------------------------------------------------
    summary_dir = REPO_ROOT / "nnUNet_results_ET" / getattr(config, "DATASET_NAME", "Dataset202_BraTS")
    summary_dir.mkdir(parents=True, exist_ok=True)

    summary = {
        "timestamp": datetime.now().isoformat(),
        "input_folder": str(input_dir),
        "subjects": list(selected_cases),
        "input_modality": "T1c (_0001)",
        "device": args.device,
        "models": model_status,
        "overlays": overlay_records,
    }

    summary_path = summary_dir / "et_prediction_summary.json"
    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    if args.validate:
        validation_dir = summary_dir / "validation"
        validation_dir.mkdir(parents=True, exist_ok=True)
        validation_json = validation_dir / "et_validation_results.json"
        validation_csv = validation_dir / "et_validation_results.csv"

        with validation_json.open("w", encoding="utf-8") as handle:
            json.dump(validation_records, handle, indent=2, allow_nan=True)

        if validation_records:
            with validation_csv.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(validation_records[0]))
                writer.writeheader()
                writer.writerows(validation_records)

        logger.info("Validation JSON: %s", validation_json)
        logger.info("Validation CSV: %s", validation_csv)

    logger.info("=" * 75)
    logger.info("ET PREDICTION COMPLETED")
    logger.info("Run summary: %s", summary_path)


if __name__ == "__main__":
    main()
