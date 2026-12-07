#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

import nibabel as nib
import numpy as np
import pandas as pd


CLASS_CONFIG = {
    "ET": {
        "label_value": 1,
        "models": ["ResEncL", "PrimusV2S", "ET500_ResEncL"],
        "rule": "adaptive_nogt_variation",
        "variation_threshold": 0.18,
    },
    "NET": {
        "label_value": 2,
        "models": ["ResEncL", "MedNeXt_k3_pp", "MedNeXt_k5_pp"],
        "rule": "union",
        "variation_threshold": None,
    },
    "CC": {
        "label_value": 3,
        "models": ["ResEncL", "MedNeXt_k3_raw", "MedNeXt_k3_pp"],
        "rule": "intersection",
        "variation_threshold": None,
    },
    "ED": {
        "label_value": 4,
        "models": ["PrimusV3S", "MedNeXt_k5_raw", "MedNeXt_k5_pp"],
        "rule": "union",
        "variation_threshold": None,
    },
}

REGIONS_FOR_REPORT = ("ET", "NET", "CC", "ED", "TC", "WT")
TIEBREAK_CLASS_ORDER = ("NET", "ED", "ET", "CC")


def build_model_paths(repo_root: Path) -> Dict[str, Path]:

    def choose_path(*candidates: Path) -> Path:
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return candidates[0]

    base = repo_root / "nnUNet_results_all" / "Dataset202_BraTS"
    return {
        "nnUNet": base / "nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation",
        "ResEncL": base / "nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation",
        "PrimusV2S": base / "nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres/fold_2/validation",
        "PrimusV3S": base / "nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres/fold_2/validation",
        "MedNeXt_k3_raw": base / "nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw",
        "MedNeXt_k3_pp": base / "nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed",
        "MedNeXt_k5_raw": base / "nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw",
        "MedNeXt_k5_pp": base / "nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed",
        "ET500_ResEncL": choose_path(
            repo_root / "nnUNet_results/Dataset202_BraTS/nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation",
            repo_root / "nnUNet_results_ET/Dataset202_BraTS/nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation",
        ),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Evaluate class-wise ensemble and save final ensemble predictions "
            "to nnUNet/predictions."
        )
    )
    parser.add_argument(
        "--labels-dir",
        type=Path,
        default=Path("nnUNet_raw/Dataset202_BraTS/labelsTr_all"),
        help="Ground-truth labels directory for ET/NET/CC/ED/TC/WT metrics.",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("predictions"),
        help="Output root directory inside nnUNet.",
    )
    parser.add_argument(
        "--cases",
        type=str,
        default="all",
        help="Comma-separated subject IDs or filenames, or 'all'.",
    )
    parser.add_argument(
        "--no-eval",
        action="store_true",
        help="Skip metric evaluation even when labels are present.",
    )
    parser.add_argument(
        "--save-class-masks",
        action="store_true",
        help="Save ET/NET/CC/ED/TC/WT binary masks per case.",
    )
    return parser.parse_args()


def ensure_case_filename(value: str) -> str:
    return value if value.endswith(".nii.gz") else f"{value}.nii.gz"


def mask_for_region(arr: np.ndarray, label: str) -> np.ndarray:
    if label == "ET":
        return arr == 1
    if label == "NET":
        return arr == 2
    if label == "CC":
        return arr == 3
    if label == "ED":
        return arr == 4
    if label == "TC":
        return (arr == 1) | (arr == 2) | (arr == 3)
    if label == "WT":
        return arr > 0
    raise ValueError(f"Unknown region: {label}")


def metric(pred_mask: np.ndarray, gt_mask: np.ndarray) -> Tuple[float, float, int, int]:
    pred_sum = int(pred_mask.sum())
    gt_sum = int(gt_mask.sum())
    if pred_sum == 0 and gt_sum == 0:
        return 1.0, 1.0, 1, 0
    if pred_sum == 0 or gt_sum == 0:
        return 0.0, 0.0, 0, 1
    inter = int((pred_mask & gt_mask).sum())
    dice = (2.0 * inter) / (pred_sum + gt_sum)
    iou = inter / (pred_sum + gt_sum - inter)
    return float(dice), float(iou), 0, 0


def get_common_cases(model_paths: Dict[str, Path], labels_dir: Path | None) -> List[str]:
    valid_model_dirs = {
        name: path
        for name, path in model_paths.items()
        if path.exists() and any(path.glob("*.nii.gz"))
    }
    if not valid_model_dirs:
        raise RuntimeError("No model prediction directories found.")

    common = None
    for path in valid_model_dirs.values():
        names = {p.name for p in path.glob("*.nii.gz")}
        common = names if common is None else (common & names)

    if labels_dir is not None and labels_dir.exists():
        common = common & {p.name for p in labels_dir.glob("*.nii.gz")}

    cases = sorted(common) if common else []
    if not cases:
        raise RuntimeError("No common case files across model directories.")
    return cases


def select_cases(all_cases: List[str], requested: str) -> List[str]:
    if requested.strip().lower() == "all":
        return all_cases

    requested_tokens = [t.strip() for t in requested.split(",") if t.strip()]
    requested_files = [ensure_case_filename(token) for token in requested_tokens]
    missing = [c for c in requested_files if c not in all_cases]
    if missing:
        raise RuntimeError(f"Requested cases not found: {missing}")
    return requested_files


def load_case_model_arrays(
    case_name: str,
    model_paths: Dict[str, Path],
    needed_models: Iterable[str],
) -> Dict[str, np.ndarray]:
    arrays = {}
    for model_name in needed_models:
        path = model_paths[model_name] / case_name
        if not path.exists():
            raise RuntimeError(f"Missing prediction for model {model_name}: {path}")
        arrays[model_name] = np.asanyarray(nib.load(str(path)).dataobj).astype(np.uint8)
    return arrays


def build_class_mask_and_support(
    case_arrays: Dict[str, np.ndarray],
    class_name: str,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, float]]:
    cfg = CLASS_CONFIG[class_name]
    label_value = int(cfg["label_value"])
    model_list = cfg["models"]

    votes = np.zeros_like(next(iter(case_arrays.values())), dtype=np.uint8)
    for model_name in model_list:
        votes += (case_arrays[model_name] == label_value).astype(np.uint8)

    n_models = len(model_list)
    union_mask = votes > 0
    intersection_mask = votes == n_models
    support_ratio = votes.astype(np.float32) / float(n_models)

    configured_rule = cfg["rule"]
    if configured_rule == "union":
        final_mask = union_mask
        variation = float("nan")
        threshold = float("nan")
        chosen_rule = "union"
    elif configured_rule == "intersection":
        final_mask = intersection_mask
        variation = float("nan")
        threshold = float("nan")
        chosen_rule = "intersection"
    elif configured_rule == "adaptive_nogt_variation":
        union_size = int(union_mask.sum())
        intersection_size = int(intersection_mask.sum())
        threshold = float(cfg["variation_threshold"])
        variation = 0.0 if union_size == 0 else 1.0 - (intersection_size / union_size)
        use_union = variation > threshold or union_size == 0
        final_mask = union_mask if use_union else intersection_mask
        chosen_rule = "union" if use_union else "intersection"
    else:
        raise RuntimeError(f"Unsupported rule: {configured_rule}")

    details = {
        "configured_rule": configured_rule,
        "chosen_effective_rule": chosen_rule,
        "variation": variation,
        "variation_threshold": threshold,
        "union_size": int(union_mask.sum()),
        "intersection_size": int(intersection_mask.sum()),
    }
    return final_mask, support_ratio, details


def fuse_final_labels(class_masks: Dict[str, np.ndarray], class_supports: Dict[str, np.ndarray]) -> np.ndarray:
    out_shape = next(iter(class_masks.values())).shape
    final = np.zeros(out_shape, dtype=np.uint8)

    score_stack = []
    label_values = []
    for class_name in TIEBREAK_CLASS_ORDER:
        mask = class_masks[class_name]
        support = class_supports[class_name]
        score = np.where(mask, support, -1.0).astype(np.float32)
        score_stack.append(score)
        label_values.append(int(CLASS_CONFIG[class_name]["label_value"]))

    scores = np.stack(score_stack, axis=0)
    best_idx = np.argmax(scores, axis=0)
    best_score = np.max(scores, axis=0)

    has_class = best_score >= 0
    out_values = np.array(label_values, dtype=np.uint8)
    final[has_class] = out_values[best_idx[has_class]]
    return final


def save_binary_region_masks(
    final_pred: np.ndarray,
    case_name: str,
    ref_img: nib.Nifti1Image,
    class_mask_dir: Path,
) -> None:
    for region in REGIONS_FOR_REPORT:
        mask = mask_for_region(final_pred, region).astype(np.uint8)
        out_dir = class_mask_dir / region
        out_dir.mkdir(parents=True, exist_ok=True)
        nib.save(
            nib.Nifti1Image(mask, ref_img.affine, ref_img.header),
            str(out_dir / case_name),
        )


def main() -> None:
    args = parse_args()
    repo_root = Path(__file__).resolve().parent

    labels_dir = args.labels_dir if args.labels_dir.is_absolute() else repo_root / args.labels_dir
    output_root = args.output_root if args.output_root.is_absolute() else repo_root / args.output_root

    pred_dir = output_root / "ensemble"
    report_dir = output_root / "reports"
    class_mask_dir = output_root / "class_masks"
    pred_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    model_paths = build_model_paths(repo_root)
    needed_models = sorted({m for cfg in CLASS_CONFIG.values() for m in cfg["models"]})
    for model_name in needed_models:
        model_path = model_paths.get(model_name)
        if model_path is None or not model_path.exists():
            raise RuntimeError(f"Missing required model directory for {model_name}: {model_path}")

    all_cases = get_common_cases(model_paths, labels_dir if labels_dir.exists() else None)
    target_cases = select_cases(all_cases, args.cases)

    run_cfg = {
        "output_root": str(output_root),
        "labels_dir": str(labels_dir),
        "evaluate": not args.no_eval,
        "save_class_masks": bool(args.save_class_masks),
        "cases_requested": args.cases,
        "cases_selected": target_cases,
        "class_config": CLASS_CONFIG,
        "tiebreak_order": list(TIEBREAK_CLASS_ORDER),
        "model_paths": {k: str(v) for k, v in model_paths.items()},
    }
    (report_dir / "run_config.json").write_text(json.dumps(run_cfg, indent=2), encoding="utf-8")

    selection_rows = []
    volume_rows = []
    metric_rows = []

    for index, case_name in enumerate(target_cases, start=1):
        case_arrays = load_case_model_arrays(case_name, model_paths, needed_models)

        class_masks = {}
        class_supports = {}
        for class_name in ("ET", "NET", "CC", "ED"):
            class_mask, class_support, details = build_class_mask_and_support(case_arrays, class_name)
            class_masks[class_name] = class_mask
            class_supports[class_name] = class_support

            selection_rows.append(
                {
                    "case": case_name,
                    "label": class_name,
                    "configured_rule": details["configured_rule"],
                    "chosen_effective_rule": details["chosen_effective_rule"],
                    "variation": details["variation"],
                    "variation_threshold": details["variation_threshold"],
                    "union_size": details["union_size"],
                    "intersection_size": details["intersection_size"],
                }
            )

        final_pred = fuse_final_labels(class_masks, class_supports)

        ref_img = nib.load(str(model_paths[CLASS_CONFIG["NET"]["models"][0]] / case_name))
        nib.save(
            nib.Nifti1Image(final_pred.astype(np.uint8), ref_img.affine, ref_img.header),
            str(pred_dir / case_name),
        )

        voxel_volume_mm3 = float(abs(np.linalg.det(ref_img.affine[:3, :3])))
        for region in REGIONS_FOR_REPORT:
            voxels = int(mask_for_region(final_pred, region).sum())
            volume_rows.append(
                {
                    "case": case_name,
                    "label": region,
                    "voxels": voxels,
                    "volume_ml": voxels * voxel_volume_mm3 / 1000.0,
                }
            )

        if args.save_class_masks:
            save_binary_region_masks(final_pred, case_name, ref_img, class_mask_dir)

        if not args.no_eval and labels_dir.exists():
            gt = np.asanyarray(nib.load(str(labels_dir / case_name)).dataobj).astype(np.uint8)
            for region in REGIONS_FOR_REPORT:
                pred_mask = mask_for_region(final_pred, region)
                gt_mask = mask_for_region(gt, region)
                dice, iou, both_empty, one_empty = metric(pred_mask, gt_mask)
                metric_rows.append(
                    {
                        "case": case_name,
                        "label": region,
                        "Dice": dice,
                        "IoU": iou,
                        "both_empty": both_empty,
                        "one_empty": one_empty,
                    }
                )

        if index % 10 == 0 or index == len(target_cases):
            print(f"processed {index}/{len(target_cases)}")

    pd.DataFrame(selection_rows).to_csv(report_dir / "selection_log_per_case.csv", index=False)
    pd.DataFrame(volume_rows).to_csv(report_dir / "predicted_volumes_per_case.csv", index=False)

    if metric_rows:
        per_case_df = pd.DataFrame(metric_rows)
        per_case_df.to_csv(report_dir / "metrics_per_case.csv", index=False)

        summary_df = (
            per_case_df.groupby("label", as_index=False)
            .agg(
                n_cases=("Dice", "count"),
                Dice=("Dice", "mean"),
                IoU=("IoU", "mean"),
                both_empty_cases=("both_empty", "sum"),
                one_empty_cases=("one_empty", "sum"),
            )
            .sort_values("label")
            .reset_index(drop=True)
        )
        summary_df.to_csv(report_dir / "metrics_summary.csv", index=False)

    print(f"done. predictions: {pred_dir}")
    print(f"done. reports: {report_dir}")


if __name__ == "__main__":
    main()