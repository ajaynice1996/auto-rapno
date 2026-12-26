#!/usr/bin/env python3

"""
Standalone prediction for the configured four-sequence nnU-Net v2 models.

Input files:
    CASE_0000.nii.gz  T1n
    CASE_0001.nii.gz  T1c
    CASE_0002.nii.gz  T2f
    CASE_0003.nii.gz  T2w

Usage:
    python predict_multimodels.py --subject BraTSPED_00003
    python predict_multimodels.py --model resencunet_l --model primus_v2s --all

This script does not build an ensemble. Its purpose is to save independent
prediction label maps and QC images for later class-specific selection.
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
CHANNEL_SUFFIXES = ("0000", "0001", "0002", "0003")
CLASS_COLORS = {
    1: (1.0, 0.10, 0.10),  # ET - red
    2: (0.10, 0.45, 1.00), # NET - blue
    3: (1.00, 0.85, 0.10), # CC - yellow
    4: (0.10, 0.85, 0.35), # ED - green
}

CLASS_NAMES = {1: "ET", 2: "NET", 3: "CC", 4: "ED"}

def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

logger = logging.getLogger("multimodel_prediction")


def parse_args() -> argparse.Namespace:
    import config

    choices = tuple(
        model["key"] for model in config.MODELS
        if model.get("enabled", True)
        and model.get("framework", "nnunetv2").lower() == "nnunetv2"
    )

    parser = argparse.ArgumentParser(description="Run selected four-sequence nnU-Net v2 models independently.")
    parser.add_argument("--input", type=Path, default=None)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subject")
    selection.add_argument("--subjects", nargs="+")
    selection.add_argument("--all", action="store_true")
    parser.add_argument("--model", action="append", choices=choices, default=[], help="Repeat to select models.")
    parser.add_argument("--device", choices=("cuda", "cpu", "mps"), default="cuda")
    parser.add_argument("--npp", type=int, default=2)
    parser.add_argument("--nps", type=int, default=2)
    parser.add_argument("--checkpoint")
    parser.add_argument("--disable-tta", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--no-overlay", action="store_true")
    return parser.parse_args()


def normalize_subject_id(subject: str) -> str:
    subject = subject.removesuffix(".nii.gz")
    if subject.startswith("BraTSPED_"):
        suffix = subject.removeprefix("BraTSPED_")
        if suffix.isdigit():
            return f"BraTSPED_{int(suffix):05d}"
    return subject


def resolve_input_dir(args: argparse.Namespace) -> Path:
    import config
    if args.input is not None:
        path = args.input.expanduser()
    else:
        path = Path(config.INPUT_SUBFOLDER)
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path.resolve()


def discover_cases(input_dir: Path) -> dict[str, dict[str, Path]]:
    cases: dict[str, dict[str, Path]] = {}
    for channel in CHANNEL_SUFFIXES:
        for path in input_dir.glob(f"*_{channel}.nii.gz"):
            subject = path.name.removesuffix(f"_{channel}.nii.gz")
            cases.setdefault(subject, {})[channel] = path.resolve()

    complete = {}
    for subject, channels in sorted(cases.items()):
        missing = [channel for channel in CHANNEL_SUFFIXES if channel not in channels]
        if missing:
            logger.warning("Skipping %s; missing channels: %s", subject, missing)
        else:
            complete[subject] = channels
    return complete


def select_cases(cases: dict[str, dict[str, Path]], args: argparse.Namespace) -> dict[str, dict[str, Path]]:
    if args.subject:
        requested = [normalize_subject_id(args.subject)]
    elif args.subjects:
        requested = [normalize_subject_id(subject) for subject in args.subjects]
    else:
        requested = sorted(cases)

    selected = {subject: cases[subject] for subject in requested if subject in cases}
    if not selected:
        raise RuntimeError("No valid subjects were selected.")
    return selected


def get_selected_models(args: argparse.Namespace) -> list[dict]:
    import config
    available = {
        model["key"]: model for model in config.MODELS
        if model.get("enabled", True)
        and model.get("framework", "nnunetv2").lower() == "nnunetv2"
    }
    requested = set(args.model) if args.model else set(available)
    unknown = requested - set(available)
    if unknown:
        raise RuntimeError(f"Unknown or disabled model keys: {sorted(unknown)}")
    return [available[key] for key in available if key in requested]


def resolve_model_dir(model: dict) -> Path:
    path = Path(model["model_dir"])
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path.resolve()


def validate_model(model: dict, args: argparse.Namespace) -> tuple[Path, tuple[int, ...], str]:
    model_dir = resolve_model_dir(model)
    folds = tuple(model.get("folds", (2,)))
    checkpoint = args.checkpoint or model.get("checkpoint", "checkpoint_best.pth")

    if not model_dir.is_dir():
        raise FileNotFoundError(f"Model directory not found: {model_dir}")
    for name in ("dataset.json", "plans.json"):
        if not (model_dir / name).is_file():
            raise FileNotFoundError(f"Missing metadata: {model_dir / name}")
    for fold in folds:
        path = model_dir / f"fold_{fold}" / checkpoint
        if not path.is_file():
            raise FileNotFoundError(f"Missing checkpoint: {path}")
    return model_dir, folds, checkpoint


def run_model(model: dict, cases: dict[str, dict[str, Path]], args: argparse.Namespace) -> None:
    import torch
    from nnunetv2.inference.predict_from_raw_data import nnUNetPredictor

    model_dir, folds, checkpoint = validate_model(model, args)
    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA requested but unavailable")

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
    predictor.initialize_from_trained_model_folder(str(model_dir), use_folds=folds, checkpoint_name=checkpoint)

    for fold in folds:
        output_dir = model_dir / f"fold_{fold}" / "predictions"
        output_dir.mkdir(parents=True, exist_ok=True)
        for subject in cases:
            for suffix in (".nii.gz", ".nii"):
                stale = output_dir / f"{subject}{suffix}"
                if stale.exists():
                    stale.unlink()

        input_lists = [[str(channels[channel]) for channel in CHANNEL_SUFFIXES] for channels in cases.values()]
        predictor.predict_from_files(
            input_lists,
            str(output_dir),
            save_probabilities=False,
            overwrite=True,
            num_processes_preprocessing=args.npp,
            num_processes_segmentation_export=args.nps,
        )


def load_nifti(path: Path):
    image = nib.load(str(path))
    array = np.asarray(image.dataobj)
    if array.ndim != 3:
        raise ValueError(f"Expected 3D NIfTI, got {array.shape}: {path}")
    return image, array


def robust_normalize(array: np.ndarray) -> np.ndarray:
    values = array[np.isfinite(array)]
    if values.size:
        low, high = np.percentile(values, (1, 99))
    else:
        low, high = float(array.min()), float(array.max())
    if high <= low:
        low, high = float(array.min()), float(array.max())
    if high <= low:
        return np.zeros_like(array, dtype=np.float32)
    return np.clip((array - low) / (high - low), 0, 1).astype(np.float32)


def make_multiclass_overlay(subject: str, t1n_path: Path, prediction_path: Path, output_path: Path) -> dict:
    """Create a 2-row, 4-column QC: MRI only and MRI with all four classes."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("matplotlib is required for overlay QC") from exc

    mri_image = nib.as_closest_canonical(nib.load(str(t1n_path)))
    pred_image = nib.as_closest_canonical(nib.load(str(prediction_path)))
    mri = np.asarray(mri_image.get_fdata(dtype=np.float32))
    pred = np.asarray(pred_image.dataobj).astype(np.uint8)

    if mri.shape != pred.shape:
        raise ValueError(f"Geometry mismatch: T1n={mri.shape}, prediction={pred.shape}")
    if not np.allclose(mri_image.affine, pred_image.affine, atol=1e-4):
        raise ValueError("T1n and prediction affine matrices differ.")

    mri = robust_normalize(mri)
    foreground = np.argwhere(pred > 0)
    if foreground.size:
        center = tuple(int(round(value)) for value in foreground.mean(axis=0))
    else:
        center = tuple(length // 2 for length in mri.shape)

    sagittal, coronal, axial = center
    slice_plan = (
        ("Axial", mri[:, :, axial], pred[:, :, axial], axial),
        ("Coronal", mri[:, coronal, :], pred[:, coronal, :], coronal),
        ("Sagittal", mri[sagittal, :, :], pred[sagittal, :, :], sagittal),
    )

    fig, axes = plt.subplots(2, 3, figsize=(15, 9), dpi=150)
    fig.suptitle(f"{subject} — four-class prediction QC", fontsize=15)

    for col, (view_name, image_slice, label_slice, slice_number) in enumerate(slice_plan):
        image_display = np.rot90(image_slice)
        label_display = np.rot90(label_slice)

        axes[0, col].imshow(image_display, cmap="gray", origin="upper", vmin=0, vmax=1, interpolation="nearest")
        axes[0, col].set_title(f"{view_name} | Slice {slice_number} | T1n", fontsize=10)
        axes[0, col].axis("off")

        axes[1, col].imshow(image_display, cmap="gray", origin="upper", vmin=0, vmax=1, interpolation="nearest")
        rgba = np.zeros((*label_display.shape, 4), dtype=np.float32)
        for label, color in CLASS_COLORS.items():
            mask = label_display == label
            rgba[mask, :3] = color
            rgba[mask, 3] = 0.72
        axes[1, col].imshow(rgba, origin="upper", interpolation="nearest")
        axes[1, col].set_title(f"{view_name} | ET NET CC ED", fontsize=10)
        axes[1, col].axis("off")

    legend_handles = [
        plt.Line2D([0], [0], marker="s", color="none", markerfacecolor=CLASS_COLORS[label], markersize=8, label=CLASS_NAMES[label])
        for label in CLASS_NAMES
    ]
    fig.legend(handles=legend_handles, loc="lower right", ncol=4, frameon=True)
    fig.text(0.01, 0.67, "T1n only", rotation="vertical", fontsize=11, va="center")
    fig.text(0.01, 0.27, "Tumor labels", rotation="vertical", fontsize=11, va="center")
    fig.tight_layout(rect=(0.025, 0.04, 1, 0.95))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    counts = {CLASS_NAMES[label]: int(np.count_nonzero(pred == label)) for label in CLASS_NAMES}
    return {"subject": subject, "class_voxels": counts, "overlay_png": str(output_path)}


def find_prediction(model_dir: Path, folds: tuple[int, ...], subject: str) -> Path:
    if len(folds) != 1:
        raise RuntimeError(f"Standalone workflow expects one fold; configured folds={folds}")
    prediction_dir = model_dir / f"fold_{folds[0]}" / "predictions"
    for name in (f"{subject}.nii.gz", f"{subject}.nii"):
        path = prediction_dir / name
        if path.is_file():
            return path
    raise FileNotFoundError(f"Missing prediction for {subject}: {prediction_dir / subject}.nii.gz")


def main() -> None:
    setup_logging()
    args = parse_args()

    input_dir = resolve_input_dir(args)
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input folder not found: {input_dir}")

    cases = discover_cases(input_dir)
    selected_cases = select_cases(cases, args)
    models = get_selected_models(args)

    logger.info("=" * 75)
    logger.info("INDEPENDENT FOUR-SEQUENCE MULTI-MODEL PREDICTION")
    logger.info("Input: %s", input_dir)
    logger.info("Subjects: %s", list(selected_cases))
    logger.info("Models: %s", [model["key"] for model in models])

    statuses: dict[str, str] = {}

    if args.dry_run:
        for model in models:
            model_dir, folds, checkpoint = validate_model(model, args)
            logger.info("OK: %s | %s | folds=%s | checkpoint=%s", model["key"], model_dir, folds, checkpoint)
        return

    for model in models:
        key = model["key"]
        try:
            logger.info("Running %s", key)
            run_model(model, selected_cases, args)
            statuses[key] = "SUCCESS"
        except Exception as exc:
            statuses[key] = f"FAILED: {exc}"
            logger.error("Model failed: %s", key)
            logger.error(traceback.format_exc())

    overlay_records = []
    for model in models:
        key = model["key"]
        if statuses.get(key) != "SUCCESS":
            continue
        model_dir, folds, _ = validate_model(model, args)
        for subject, channels in selected_cases.items():
            try:
                prediction_path = find_prediction(model_dir, folds, subject)
                if not args.no_overlay:
                    qc_dir = model_dir / f"fold_{folds[0]}" / "qc_overlays"
                    record = make_multiclass_overlay(
                        subject,
                        channels["0000"],
                        prediction_path,
                        qc_dir / f"{subject}_fourclass_overlay.png",
                    )
                    record["model"] = key
                    overlay_records.append(record)
            except Exception as exc:
                logger.exception("QC failed for %s / %s: %s", subject, key, exc)

    import config
    summary_dir = REPO_ROOT / "nnUNet_results" / config.DATASET_NAME
    summary_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "timestamp": datetime.now().isoformat(),
        "input_folder": str(input_dir),
        "subjects": list(selected_cases),
        "device": args.device,
        "models": statuses,
        "overlays": overlay_records,
    }
    summary_path = summary_dir / "batch_multimodel_prediction_summary.json"
    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)

    logger.info("Prediction workflow completed")
    logger.info("Run summary: %s", summary_path)


if __name__ == "__main__":
    main()
