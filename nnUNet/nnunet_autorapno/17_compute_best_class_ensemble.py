#!/usr/bin/env python3
"""Write the selected majority class ensemble for the validation subjects.

This script fuses already-saved predictions. It does not run inference and it
does not overwrite `class_ensembles`.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

import nibabel as nib
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
VAL_FILE = NNUNET_ROOT / "brain_tumor_reporting" / "VAL.TXT"
LABEL_DIR = NNUNET_ROOT / "nnUNet_raw" / "Dataset202_BraTS" / "labelsTr"
OUTPUT_ROOT = NNUNET_ROOT / "nnUNet_results" / "Dataset202_BraTS" / "best_class_ensemble"

MODEL_FOLDERS = {
    "nnUNet": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation",
    "ResEncL": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation",
    "PrimusV3S": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres/fold_2/validation",
    "MedNeXt_k3_pp": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed",
    "MedNeXt_k5_raw": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw",
    "MedNeXt_k5_pp": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed",
    "ET500_ResEncL": NNUNET_ROOT / "nnUNet_results_ET/Dataset202_BraTS/nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation",
}
SELECTED = {
    "ET": ("PrimusV3S", "MedNeXt_k5_pp", "ET500_ResEncL"),
    "NET": ("ResEncL", "PrimusV3S", "MedNeXt_k3_pp"),
    "CC": ("nnUNet", "ResEncL", "MedNeXt_k3_pp"),
    "ED": ("nnUNet", "ResEncL", "MedNeXt_k3_pp", "MedNeXt_k5_raw"),
}
CLASS_LABELS = {"ET": 1, "NET": 2, "CC": 3, "ED": 4}
PRIORITY = ("ED", "CC", "NET", "ET")
METRIC_ORDER = ("ET", "NET", "CC", "ED", "TC", "WT")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compute the selected majority class ensemble.")
    parser.add_argument("--subject")
    parser.add_argument("--subjects", nargs="+")
    parser.add_argument("--all", action="store_true")
    return parser.parse_args()


def val_subjects() -> list[str]:
    return re.findall(r"BraTSPED_\d+", VAL_FILE.read_text())


def normalize_subject_id(subject: str) -> str:
    subject = subject.removesuffix(".nii.gz")
    if subject.startswith("BraTSPED_"):
        suffix = subject.removeprefix("BraTSPED_")
        if suffix.isdigit():
            return f"BraTSPED_{int(suffix):05d}"
    return subject


def select_subjects(args: argparse.Namespace) -> list[str]:
    available = val_subjects()
    if args.subject:
        requested = [normalize_subject_id(args.subject)]
    elif args.subjects:
        requested = [normalize_subject_id(subject) for subject in args.subjects]
    elif args.all:
        requested = available
    else:
        raise RuntimeError("Select subjects with --subject, --subjects, or --all.")
    missing = [subject for subject in requested if subject not in available]
    if missing:
        raise RuntimeError(f"Subjects are not in VAL.TXT: {missing}")
    return requested


def load_nifti(path: Path):
    image = nib.load(str(path))
    array = np.asanyarray(image.dataobj)
    if array.ndim != 3:
        raise ValueError(f"Expected 3D segmentation, got {array.shape}: {path}")
    return image, array.astype(np.uint8)


def save_nifti(array: np.ndarray, reference_image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = reference_image.header.copy()
    header.set_data_dtype(np.uint8)
    image = nib.Nifti1Image(array.astype(np.uint8), reference_image.affine, header=header)
    nib.save(image, str(path))


def majority_mask(arrays: list[np.ndarray], label: int) -> np.ndarray:
    votes = np.zeros(arrays[0].shape, dtype=np.uint8)
    for array in arrays:
        if array.shape != votes.shape:
            raise ValueError("Prediction arrays have different shapes.")
        votes += (array == label).astype(np.uint8)
    return votes >= ((len(arrays) // 2) + 1)


def assemble(class_masks: dict[str, np.ndarray]) -> np.ndarray:
    ensemble = np.zeros(class_masks["ET"].shape, dtype=np.uint8)
    for name in PRIORITY:
        ensemble[class_masks[name]] = CLASS_LABELS[name]
    return ensemble


def class_mask(volume: np.ndarray, name: str) -> np.ndarray:
    if name == "TC":
        return np.isin(volume, [1, 2, 3])
    if name == "WT":
        return volume > 0
    return volume == CLASS_LABELS[name]


def dice_binary(pred: np.ndarray, gt: np.ndarray) -> float:
    denominator = int(pred.sum()) + int(gt.sum())
    if denominator == 0:
        return 1.0
    return float(2 * np.count_nonzero(pred & gt) / denominator)


def score_volume(pred: np.ndarray, gt: np.ndarray) -> dict[str, float]:
    return {name: dice_binary(class_mask(pred, name), class_mask(gt, name)) for name in METRIC_ORDER}


def load_sources(subject: str) -> tuple[object, dict[str, np.ndarray]]:
    arrays: dict[str, np.ndarray] = {}
    reference = None
    for name, folder in MODEL_FOLDERS.items():
        path = folder / f"{subject}.nii.gz"
        if not path.is_file():
            raise FileNotFoundError(path)
        image, array = load_nifti(path)
        arrays[name] = array
        if reference is None:
            reference = image
        elif array.shape != arrays[next(iter(arrays))].shape:
            raise ValueError(f"Shape mismatch for {subject}: {name}")
    return reference, arrays


def main() -> None:
    args = parse_args()
    subjects = select_subjects(args)
    details_root = OUTPUT_ROOT / "details"
    records = []

    for subject in subjects:
        print(f"Ensembling {subject}", flush=True)
        reference, arrays = load_sources(subject)
        class_masks = {}
        for class_name, sources in SELECTED.items():
            class_masks[class_name] = majority_mask(
                [arrays[source] for source in sources],
                CLASS_LABELS[class_name],
            )

        ensemble = assemble(class_masks)
        subject_dir = details_root / subject
        class_files = {}
        for class_name, mask in class_masks.items():
            output_path = subject_dir / f"{class_name}_majority.nii.gz"
            save_nifti(mask.astype(np.uint8), reference, output_path)
            class_files[class_name] = str(output_path)

        ensemble_path = OUTPUT_ROOT / f"{subject}.nii.gz"
        save_nifti(ensemble, reference, ensemble_path)

        gt_path = LABEL_DIR / f"{subject}.nii.gz"
        _, ground_truth = load_nifti(gt_path)
        if ground_truth.shape != ensemble.shape:
            raise ValueError(f"Ground truth and ensemble shapes differ for {subject}")
        dice = score_volume(ensemble, ground_truth)
        records.append(
            {
                "subject": subject,
                "ensemble_prediction": str(ensemble_path),
                "class_masks": class_files,
                "sources": {name: list(sources) for name, sources in SELECTED.items()},
                "rule": "majority",
                "ground_truth": str(gt_path),
                "dice": dice,
            }
        )

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    summary_json = OUTPUT_ROOT / "ensemble_summary.json"
    summary_json.write_text(json.dumps(records, indent=2), encoding="utf-8")

    csv_path = OUTPUT_ROOT / "ensemble_summary.csv"
    rows = []
    for record in records:
        row = {
            "subject": record["subject"],
            "ensemble_prediction": record["ensemble_prediction"],
            "et_sources": ",".join(record["sources"]["ET"]),
            "net_sources": ",".join(record["sources"]["NET"]),
            "cc_sources": ",".join(record["sources"]["CC"]),
            "ed_sources": ",".join(record["sources"]["ED"]),
        }
        for name, score in record["dice"].items():
            row[f"dice_{name}"] = score
        rows.append(row)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    means = {
        name: float(np.mean([record["dice"][name] for record in records]))
        for name in METRIC_ORDER
    }
    means["mean_4class"] = float(np.mean([means[name] for name in ("ET", "NET", "CC", "ED")]))
    print(json.dumps({"n_subjects": len(records), "mean_dsc": means, "output": str(OUTPUT_ROOT)}, indent=2))


if __name__ == "__main__":
    main()
