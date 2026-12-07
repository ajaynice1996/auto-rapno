#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

import nibabel as nib
import numpy as np

from evaluate import (
    CLASS_CONFIG,
    REGIONS_FOR_REPORT,
    build_class_mask_and_support,
    build_model_paths,
    ensure_case_filename,
    fuse_final_labels,
    load_case_model_arrays,
    mask_for_region,
    metric,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Single-subject class-wise ensemble prediction using selected "
            "nnUNet model outputs."
        )
    )
    parser.add_argument(
        "--subject",
        type=str,
        required=True,
        help="Subject ID like BraTSPED_00005, or filename .nii.gz.",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("predictions"),
        help="Output root directory inside nnUNet.",
    )
    parser.add_argument(
        "--labels-dir",
        type=Path,
        default=Path("nnUNet_raw/Dataset202_BraTS/labelsTr_all"),
        help="Optional labels dir for single-case ET/NET/CC/ED/TC/WT metrics.",
    )
    parser.add_argument(
        "--save-class-masks",
        action="store_true",
        help="Save ET/NET/CC/ED/TC/WT binary masks for this subject.",
    )
    parser.add_argument(
        "--no-eval",
        action="store_true",
        help="Skip metric evaluation even when label file exists.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    repo_root = Path(__file__).resolve().parent

    output_root = args.output_root if args.output_root.is_absolute() else repo_root / args.output_root
    labels_dir = args.labels_dir if args.labels_dir.is_absolute() else repo_root / args.labels_dir

    ensemble_dir = output_root / "ensemble"
    report_dir = output_root / "single_case_reports"
    class_mask_dir = output_root / "class_masks"
    ensemble_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    model_paths = build_model_paths(repo_root)
    needed_models = sorted({m for cfg in CLASS_CONFIG.values() for m in cfg["models"]})

    for model_name in needed_models:
        model_dir = model_paths.get(model_name)
        if model_dir is None or not model_dir.exists():
            raise RuntimeError(f"Missing model directory for {model_name}: {model_dir}")

    case_name = ensure_case_filename(args.subject)
    case_arrays = load_case_model_arrays(case_name, model_paths, needed_models)

    class_masks = {}
    class_supports = {}
    selection_lines = []

    for class_name in ("ET", "NET", "CC", "ED"):
        class_mask, class_support, details = build_class_mask_and_support(case_arrays, class_name)
        class_masks[class_name] = class_mask
        class_supports[class_name] = class_support
        selection_lines.append(
            (
                f"{class_name}: configured={details['configured_rule']} | "
                f"effective={details['chosen_effective_rule']} | "
                f"union={details['union_size']} | intersection={details['intersection_size']} | "
                f"variation={details['variation']} | threshold={details['variation_threshold']}"
            )
        )

    final_pred = fuse_final_labels(class_masks, class_supports)

    ref_img = nib.load(str(model_paths[CLASS_CONFIG["NET"]["models"][0]] / case_name))
    out_pred_path = ensemble_dir / case_name
    nib.save(
        nib.Nifti1Image(final_pred.astype(np.uint8), ref_img.affine, ref_img.header),
        str(out_pred_path),
    )

    voxel_volume_mm3 = float(abs(np.linalg.det(ref_img.affine[:3, :3])))
    volume_lines = []
    for region in REGIONS_FOR_REPORT:
        voxels = int(mask_for_region(final_pred, region).sum())
        volume_ml = voxels * voxel_volume_mm3 / 1000.0
        volume_lines.append(f"{region}: voxels={voxels}, volume_ml={volume_ml:.3f}")

    if args.save_class_masks:
        for region in REGIONS_FOR_REPORT:
            mask = mask_for_region(final_pred, region).astype(np.uint8)
            region_dir = class_mask_dir / region
            region_dir.mkdir(parents=True, exist_ok=True)
            nib.save(
                nib.Nifti1Image(mask, ref_img.affine, ref_img.header),
                str(region_dir / case_name),
            )

    metric_lines = []
    if not args.no_eval:
        gt_path = labels_dir / case_name
        if gt_path.exists():
            gt = np.asanyarray(nib.load(str(gt_path)).dataobj).astype(np.uint8)
            metric_lines.append("Metrics (Dice/IoU) with empty-case policy both-empty=1 and one-empty=0:")
            for region in REGIONS_FOR_REPORT:
                pred_mask = mask_for_region(final_pred, region)
                gt_mask = mask_for_region(gt, region)
                dice, iou, both_empty, one_empty = metric(pred_mask, gt_mask)
                metric_lines.append(
                    f"{region}: Dice={dice:.4f}, IoU={iou:.4f}, both_empty={both_empty}, one_empty={one_empty}"
                )
        else:
            metric_lines.append(f"Ground-truth label not found for evaluation: {gt_path}")

    report_path = report_dir / f"{case_name.replace('.nii.gz', '')}_predict_report.txt"
    report_text = []
    report_text.append("Single-case class-wise ensemble prediction")
    report_text.append(f"subject: {case_name.replace('.nii.gz', '')}")
    report_text.append(f"prediction_path: {out_pred_path}")
    report_text.append("")
    report_text.append("Selection details:")
    report_text.extend(selection_lines)
    report_text.append("")
    report_text.append("Predicted tumor component volumes:")
    report_text.extend(volume_lines)
    if metric_lines:
        report_text.append("")
        report_text.extend(metric_lines)

    report_path.write_text("\n".join(report_text), encoding="utf-8")

    print(f"saved prediction: {out_pred_path}")
    if args.save_class_masks:
        print(f"saved class masks under: {class_mask_dir}")
    print(f"saved report: {report_path}")


if __name__ == "__main__":
    main()