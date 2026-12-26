#!/usr/bin/env python3
"""
Build class-specific unions or majority-vote ensembles from saved predictions.

This file does not run inference. It reads already-created prediction files,
which keeps ensemble experimentation much faster.

Examples:
    python predict_ensemble.py --subject BraTSPED_00003

    python predict_ensemble.py --subject BraTSPED_00003 --rule majority

    python predict_ensemble.py --subject BraTSPED_00003 \
        --et-model resencunet_l --et-model et_resencunet_l_500 \
        --net-model resencunet_l --net-model primus_v2s

Defaults:
    ET:  ET-only ResEncUNet-L only
    NET: all four configured multimodal nnU-Net v2 models, union
    CC:  all four configured multimodal nnU-Net v2 models, majority
    ED:  all four configured multimodal nnU-Net v2 models, union

Available fusion rules:
    union     - accept a class voxel when at least one source predicts it
    majority  - accept a class voxel when at least half of sources predict it
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

import nibabel as nib
import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
CLASS_NAMES = {1: "ET", 2: "NET", 3: "CC", 4: "ED"}
CLASS_COLORS = {
    1: (1.00, 0.10, 0.10),
    2: (0.10, 0.45, 1.00),
    3: (1.00, 0.85, 0.10),
    4: (0.10, 0.85, 0.35),
}


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fuse saved model predictions into one label map.")
    parser.add_argument("--input", type=Path, default=None)

    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subject")
    selection.add_argument("--subjects", nargs="+")
    selection.add_argument("--all", action="store_true")

    parser.add_argument("--rule", choices=("union", "majority"), default="union")
    parser.add_argument("--et-rule", choices=("union", "majority"))
    parser.add_argument("--net-rule", choices=("union", "majority"))
    parser.add_argument("--cc-rule", choices=("union", "majority"), default="majority")
    parser.add_argument("--ed-rule", choices=("union", "majority"))

    parser.add_argument("--et-model", action="append")
    parser.add_argument("--net-model", action="append")
    parser.add_argument("--cc-model", action="append")
    parser.add_argument("--ed-model", action="append")

    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--no-overlay", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="Check class source predictions without creating ensembles.")
    return parser.parse_args()


def normalize_subject_id(subject: str) -> str:
    subject = subject.removesuffix(".nii.gz")
    if subject.startswith("BraTSPED_"):
        suffix = subject.removeprefix("BraTSPED_")
        if suffix.isdigit():
            return f"BraTSPED_{int(suffix):05d}"
    return subject


def discover_cases(input_dir: Path) -> dict[str, dict[str, Path]]:
    cases: dict[str, dict[str, Path]] = {}
    for channel in range(4):
        suffix = f"_{channel:04d}.nii.gz"
        for path in input_dir.glob(f"*{suffix}"):
            subject = path.name.removesuffix(suffix)
            cases.setdefault(subject, {})[channel] = path.resolve()

    complete = {}
    for subject, channels in sorted(cases.items()):
        if all(channel in channels for channel in range(4)):
            complete[subject] = channels
    return complete


def resolve_input_dir(args: argparse.Namespace) -> Path:
    import config
    path = args.input if args.input is not None else Path(config.INPUT_SUBFOLDER)
    if not path.is_absolute():
        path = REPO_ROOT / path
    return path.resolve()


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


def get_source_locations() -> dict[str, tuple[Path, tuple[int, ...]]]:
    """Map model keys to prediction folders and configured folds."""
    import config

    sources: dict[str, tuple[Path, tuple[int, ...]]] = {}

    for model in config.MODELS:
        if not model.get("enabled", True):
            continue
        key = model["key"]
        path = Path(model["model_dir"])
        if not path.is_absolute():
            path = REPO_ROOT / path
        sources[key] = (path.resolve(), tuple(model.get("folds", (2,))))

    for model in getattr(config, "ET_MODELS", []):
        if not model.get("enabled", True):
            continue
        key = model["key"]
        path = Path(model["model_dir"])
        if not path.is_absolute():
            path = REPO_ROOT / path
        sources[key] = (path.resolve(), tuple(model.get("folds", (2,))))

    return sources


def find_prediction(model_dir: Path, folds: tuple[int, ...], subject: str) -> Path:
    if len(folds) != 1:
        raise RuntimeError(f"Standalone ensemble workflow expects one fold; got {folds}")
    prediction_dir = model_dir / f"fold_{folds[0]}" / "predictions"
    for filename in (f"{subject}.nii.gz", f"{subject}.nii"):
        path = prediction_dir / filename
        if path.is_file():
            return path
    raise FileNotFoundError(f"Missing saved prediction: {prediction_dir / (subject + '.nii.gz')}")


def load_nifti(path: Path):
    image = nib.load(str(path))
    array = np.asarray(image.dataobj)
    if array.ndim != 3:
        raise ValueError(f"Expected 3D segmentation, got {array.shape}: {path}")
    return image, array


def fuse_class(array_sources: list[np.ndarray], label: int, rule: str) -> np.ndarray:
    """Fuse one class across source arrays with union or majority support."""
    if not array_sources:
        raise RuntimeError(f"No source models supplied for {CLASS_NAMES[label]}")

    votes = np.zeros(array_sources[0].shape, dtype=np.uint8)
    for array in array_sources:
        if array.shape != votes.shape:
            raise ValueError("Prediction arrays have different shapes.")
        votes += (array == label).astype(np.uint8)

    if rule == "union":
        return votes > 0
    if rule == "majority":
        threshold = (len(array_sources) // 2) + 1
        return votes >= threshold
    raise RuntimeError(f"Unsupported fusion rule: {rule}")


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


def make_ensemble_overlay(subject: str, t1n_path: Path, ensemble_path: Path, output_path: Path, dice_by_class: dict | None = None) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise RuntimeError("matplotlib is required for QC overlays") from exc

    mri_image = nib.as_closest_canonical(nib.load(str(t1n_path)))
    ensemble_image = nib.as_closest_canonical(nib.load(str(ensemble_path)))
    mri = robust_normalize(np.asarray(mri_image.get_fdata(dtype=np.float32)))
    ensemble = np.asarray(ensemble_image.dataobj).astype(np.uint8)

    if mri.shape != ensemble.shape:
        raise ValueError("T1n and ensemble shapes differ.")

    foreground = np.argwhere(ensemble > 0)
    if foreground.size:
        sagittal, coronal, axial = tuple(int(round(value)) for value in foreground.mean(axis=0))
    else:
        sagittal, coronal, axial = tuple(length // 2 for length in mri.shape)

    views = (
        ("Axial", mri[:, :, axial], ensemble[:, :, axial], axial),
        ("Coronal", mri[:, coronal, :], ensemble[:, coronal, :], coronal),
        ("Sagittal", mri[sagittal, :, :], ensemble[sagittal, :, :], sagittal),
    )

    fig, axes = plt.subplots(2, 3, figsize=(15, 9), dpi=150)
    dice_text = ""
    if dice_by_class:
        dice_text = " | " + "  ".join(
            f"{name} Dice: {dice_by_class.get(name, float('nan')):.4f}"
            for name in ("ET", "NET", "CC", "ED")
        )
    fig.suptitle(f"{subject} — class ensemble QC{dice_text}", fontsize=13)

    for col, (name, image_slice, label_slice, slice_number) in enumerate(views):
        image_display = np.rot90(image_slice)
        label_display = np.rot90(label_slice)

        axes[0, col].imshow(image_display, cmap="gray", origin="upper", vmin=0, vmax=1, interpolation="nearest")
        axes[0, col].set_title(f"{name} | Slice {slice_number} | T1n", fontsize=10)
        axes[0, col].axis("off")

        axes[1, col].imshow(image_display, cmap="gray", origin="upper", vmin=0, vmax=1, interpolation="nearest")
        rgba = np.zeros((*label_display.shape, 4), dtype=np.float32)
        for label, color in CLASS_COLORS.items():
            mask = label_display == label
            rgba[mask, :3] = color
            rgba[mask, 3] = 0.72
        axes[1, col].imshow(rgba, origin="upper", interpolation="nearest")
        axes[1, col].set_title(f"{name} | Ensemble", fontsize=10)
        axes[1, col].axis("off")

    legend_handles = [
        plt.Line2D([0], [0], marker="s", color="none", markerfacecolor=CLASS_COLORS[label], markersize=8, label=CLASS_NAMES[label])
        for label in CLASS_NAMES
    ]
    fig.legend(handles=legend_handles, loc="lower right", ncol=4, frameon=True)
    fig.text(0.01, 0.67, "T1n only", rotation="vertical", fontsize=11, va="center")
    fig.text(0.01, 0.27, "Ensemble", rotation="vertical", fontsize=11, va="center")
    fig.tight_layout(rect=(0.025, 0.04, 1, 0.95))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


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


def calculate_dice(prediction: np.ndarray, ground_truth: np.ndarray, label: int) -> float:
    pred = prediction == label
    gt = ground_truth == label
    denominator = int(pred.sum()) + int(gt.sum())
    if denominator == 0:
        return 1.0
    return float(2 * np.count_nonzero(pred & gt) / denominator)


def save_nifti(array: np.ndarray, reference_image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = reference_image.header.copy()
    header.set_data_dtype(np.uint8)
    image = nib.Nifti1Image(array.astype(np.uint8), reference_image.affine, header=header)
    nib.save(image, str(path))


def main() -> None:
    setup_logging()
    args = parse_args()

    input_dir = resolve_input_dir(args)
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input folder not found: {input_dir}")

    import config

    cases = discover_cases(input_dir)
    selected_cases = select_cases(cases, args)
    sources = get_source_locations()

    four_model_keys = [
        model["key"] for model in config.MODELS
        if model.get("enabled", True)
        and model.get("framework", "nnunetv2").lower() == "nnunetv2"
    ]

    default_et = [
        key for key in ("et_resencunet_l_500",)
        if key in sources
    ]
    if not (args.et_model or default_et):
        raise RuntimeError(
            "No ET source is available. Enable et_resencunet_l_500 in config.py "
            "or pass --et-model."
        )

    class_source_keys = {
        "ET": args.et_model or default_et,
        "NET": args.net_model or four_model_keys,
        "CC": args.cc_model or four_model_keys,
        "ED": args.ed_model or four_model_keys,
    }

    class_rules = {
        "ET": args.et_rule or args.rule,
        "NET": args.net_rule or args.rule,
        "CC": args.cc_rule,
        "ED": args.ed_rule or args.rule,
    }

    unknown = sorted({key for keys in class_source_keys.values() for key in keys if key not in sources})
    if unknown:
        raise RuntimeError(f"Unknown or unavailable model keys: {unknown}")

    if args.dry_run:
        logger = logging.getLogger("ensemble_prediction")
        logger.info("Dry run: ensemble inputs")
        for class_name, model_keys in class_source_keys.items():
            logger.info("%s rule=%s sources=%s", class_name, class_rules[class_name], model_keys)
            for model_key in model_keys:
                model_dir, folds = sources[model_key]
                for subject in selected_cases:
                    try:
                        prediction_path = find_prediction(model_dir, folds, subject)
                        logger.info("OK: %s / %s / %s", class_name, model_key, prediction_path)
                    except Exception as exc:
                        logger.warning("MISSING: %s / %s / %s / %s", class_name, model_key, subject, exc)
        return

    output_root = REPO_ROOT / "nnUNet_results" / config.DATASET_NAME / "class_ensembles"
    details_root = output_root / "details"

    gt_folder = Path(config.GROUND_TRUTH_FOLDER)
    if not gt_folder.is_absolute():
        gt_folder = REPO_ROOT / gt_folder

    records = []

    for subject, channels in selected_cases.items():
        print(f"Ensembling {subject}")

        source_arrays: dict[str, np.ndarray] = {}
        class_masks: dict[str, np.ndarray] = {}

        for class_name, model_keys in class_source_keys.items():
            arrays = []
            for model_key in model_keys:
                model_dir, folds = sources[model_key]
                prediction_path = find_prediction(model_dir, folds, subject)
                _, prediction = load_nifti(prediction_path)
                arrays.append(prediction)
                source_arrays.setdefault(model_key, prediction)

            label = next(label for label, name in CLASS_NAMES.items() if name == class_name)
            class_masks[class_name] = fuse_class(arrays, label, class_rules[class_name])

        # Priority ties: ED < CC < NET < ET. ET wins true overlaps.
        ensemble = np.zeros(class_masks["ET"].shape, dtype=np.uint8)
        for class_name in ("ED", "CC", "NET", "ET"):
            label = next(label for label, name in CLASS_NAMES.items() if name == class_name)
            ensemble[class_masks[class_name]] = label

        reference_path = find_prediction(*sources[class_source_keys["ET"][0]], subject) if class_source_keys["ET"] else None
        reference_image, _ = load_nifti(reference_path)

        subject_dir = details_root / subject
        subject_dir.mkdir(parents=True, exist_ok=True)

        class_files = {}
        for class_name, mask in class_masks.items():
            output_path = subject_dir / f"{class_name}_{class_rules[class_name]}.nii.gz"
            save_nifti(mask.astype(np.uint8), reference_image, output_path)
            class_files[class_name] = str(output_path)

        ensemble_path = output_root / f"{subject}.nii.gz"
        save_nifti(ensemble, reference_image, ensemble_path)

        gt_path = find_ground_truth(subject, gt_folder)
        dice_by_class = None
        if args.validate and gt_path is not None:
            gt_image, ground_truth = load_nifti(gt_path)
            if ground_truth.shape != ensemble.shape:
                raise ValueError("Ground truth and ensemble shapes differ.")
            dice_by_class = {
                name: calculate_dice(ensemble, ground_truth, label)
                for label, name in CLASS_NAMES.items()
            }

        if not args.no_overlay:
            make_ensemble_overlay(
                subject,
                channels[0],
                ensemble_path,
                output_root / "qc_overlays" / f"{subject}_ensemble_overlay.png",
                dice_by_class=dice_by_class,
            )

        records.append({
            "subject": subject,
            "ensemble_prediction": str(ensemble_path),
            "class_masks": class_files,
            "rules": class_rules,
            "sources": class_source_keys,
            "ground_truth": str(gt_path) if gt_path is not None else None,
            "dice": dice_by_class,
        })

    output_root.mkdir(parents=True, exist_ok=True)
    summary_path = output_root / "ensemble_summary.json"
    with summary_path.open("w", encoding="utf-8") as handle:
        json.dump(records, handle, indent=2, allow_nan=True)

    csv_path = output_root / "ensemble_summary.csv"
    if records:
        rows = []
        for record in records:
            row = {
                "subject": record["subject"],
                "ensemble_prediction": record["ensemble_prediction"],
                "et_rule": record["rules"]["ET"],
                "net_rule": record["rules"]["NET"],
                "cc_rule": record["rules"]["CC"],
                "ed_rule": record["rules"]["ED"],
                "et_sources": ",".join(record["sources"]["ET"]),
                "net_sources": ",".join(record["sources"]["NET"]),
                "cc_sources": ",".join(record["sources"]["CC"]),
                "ed_sources": ",".join(record["sources"]["ED"]),
            }
            if record["dice"]:
                for name, score in record["dice"].items():
                    row[f"dice_{name}"] = score
            rows.append(row)
        with csv_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    logging.getLogger("ensemble_prediction").info("Ensemble summary: %s", summary_path)


if __name__ == "__main__":
    setup_logging()
    main()
