#!/usr/bin/env python3
"""Re-score recommended ensemble candidates. Does not write segmentation masks."""

from __future__ import annotations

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
CURRENT_ENSEMBLE_DIR = NNUNET_ROOT / "nnUNet_results" / "Dataset202_BraTS" / "class_ensembles"
PREVIOUS_SUMMARY = NNUNET_ROOT / "nnUNet_results" / "COMPLETE_PEDBRATSSAM_MODEL" / "ensemble_all_rules_summary.csv"

ALL_CLASS_MODELS = {
    "nnUNet": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation",
    "ResEncL": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation",
    "PrimusV2S": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres/fold_2/validation",
    "PrimusV3S": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres/fold_2/validation",
    "MedNeXt_k3_raw": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS copy/nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw",
    "MedNeXt_k3_pp": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS copy/nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed",
    "MedNeXt_k5_raw": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS copy/nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw",
    "MedNeXt_k5_pp": NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS copy/nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed",
}
ET_ONLY_MODELS = {
    "ET500_ResEncL": NNUNET_ROOT / "nnUNet_results_ET/Dataset202_BraTS/nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation",
    "ETvar_ResEncL_A": NNUNET_ROOT / "nnUNet_results_ET_variant/Dataset202_BraTS/et_eval/predictions/nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres",
    "ETvar_ResEncL_B": NNUNET_ROOT / "nnUNet_results_ET_variant/Dataset202_BraTS/et_eval/predictions/nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres1",
}
CLASS_LABELS = {"ET": 1, "NET": 2, "CC": 3, "ED": 4}
METRIC_ORDER = ["ET", "NET", "CC", "ED", "TC", "WT"]
PRIORITY = ("ED", "CC", "NET", "ET")
PREVIOUS_ADAPTIVE = {
    "ET": ("MedNeXt_k3_pp", "MedNeXt_k5_pp", "ET500_ResEncL"),
    "NET": ("nnUNet", "PrimusV3S", "MedNeXt_k3_raw", "MedNeXt_k3_pp"),
    "CC": ("nnUNet", "ResEncL", "MedNeXt_k3_pp", "MedNeXt_k5_pp"),
    "ED": ("nnUNet", "MedNeXt_k3_pp", "MedNeXt_k5_pp"),
}


def val_subjects() -> list[str]:
    return re.findall(r"BraTSPED_\d+", VAL_FILE.read_text())


def load_array(path: Path) -> np.ndarray:
    image = nib.as_closest_canonical(nib.load(str(path)))
    return np.asanyarray(image.dataobj)


def dice_binary(pred: np.ndarray, gt: np.ndarray) -> float:
    denominator = int(pred.sum()) + int(gt.sum())
    if denominator == 0:
        return 1.0
    return float(2 * np.count_nonzero(pred & gt) / denominator)


def class_mask(volume: np.ndarray, name: str) -> np.ndarray:
    if name == "TC":
        return np.isin(volume, [1, 2, 3])
    if name == "WT":
        return volume > 0
    return volume == CLASS_LABELS[name]


def score_volume(pred: np.ndarray, gt: np.ndarray) -> dict[str, float]:
    return {name: dice_binary(class_mask(pred, name), class_mask(gt, name)) for name in METRIC_ORDER}


def mean_scores(rows: list[dict[str, float]]) -> dict[str, float]:
    return {name: float(np.mean([row[name] for row in rows])) for name in METRIC_ORDER}


def assemble(class_masks: dict[str, np.ndarray]) -> np.ndarray:
    ensemble = np.zeros(class_masks["ET"].shape, dtype=np.uint8)
    for name in PRIORITY:
        ensemble[class_masks[name]] = CLASS_LABELS[name]
    return ensemble


def apply_rule(votes: np.ndarray, rule: str, n_sources: int, gt_mask: np.ndarray | None = None) -> np.ndarray:
    if rule in {"single", "union"}:
        return votes > 0
    if rule == "intersection":
        return votes == n_sources
    if rule == "majority":
        return votes >= ((n_sources // 2) + 1)
    if rule == "at_least_2":
        return votes >= 2
    if rule == "adaptive_ui":
        if gt_mask is None:
            raise RuntimeError("adaptive_ui needs ground truth")
        union = votes > 0
        inter = votes == n_sources
        union_dice = dice_binary(union, gt_mask)
        inter_dice = dice_binary(inter, gt_mask)
        if inter_dice > union_dice:
            return inter
        if union_dice > inter_dice:
            return union
        union_iou = float(np.count_nonzero(union & gt_mask) / max(np.count_nonzero(union | gt_mask), 1))
        inter_iou = float(np.count_nonzero(inter & gt_mask) / max(np.count_nonzero(inter | gt_mask), 1))
        return inter if inter_iou > union_iou else union
    raise RuntimeError(rule)


def previous_candidates() -> dict[str, list[tuple[tuple[str, ...], str]]]:
    ranked: dict[str, list[tuple[float, tuple[str, ...], str]]] = {name: [] for name in CLASS_LABELS}
    with PREVIOUS_SUMMARY.open() as handle:
        for row in csv.DictReader(handle):
            label = row["label"]
            if label not in CLASS_LABELS:
                continue
            sources = tuple(row["ensemble"].split("+"))
            ranked[label].append((float(row["Dice"]), sources, row["rule"]))
    selected: dict[str, list[tuple[tuple[str, ...], str]]] = {name: [] for name in CLASS_LABELS}
    for class_name, rows in ranked.items():
        rows.sort(key=lambda item: -item[0])
        seen = set()
        for _, sources, rule in rows[:40]:
            key = (sources, rule)
            if key not in seen:
                seen.add(key)
                selected[class_name].append(key)
        for sources in PREVIOUS_ADAPTIVE[class_name],:
            for rule in ("union", "intersection", "majority", "adaptive_ui"):
                key = (sources, rule)
                if key not in seen:
                    seen.add(key)
                    selected[class_name].append(key)
        pool = list(ALL_CLASS_MODELS) if class_name != "ET" else list(ALL_CLASS_MODELS) + list(ET_ONLY_MODELS)
        for source in pool:
            key = ((source,), "single")
            if key not in seen:
                seen.add(key)
                selected[class_name].append(key)
        # Majority on the previously strongest source sets.
        for sources, _rule in list(selected[class_name]):
            if len(sources) >= 3:
                key = (sources, "majority")
                if key not in seen:
                    seen.add(key)
                    selected[class_name].append(key)
                if len(sources) >= 4:
                    key = (sources, "at_least_2")
                    if key not in seen:
                        seen.add(key)
                        selected[class_name].append(key)
    return selected


def load_case(subject: str) -> tuple[np.ndarray, dict[str, np.ndarray], np.ndarray]:
    gt = load_array(LABEL_DIR / f"{subject}.nii.gz").astype(np.uint8)
    masks: dict[str, np.ndarray] = {}
    for name, folder in ALL_CLASS_MODELS.items():
        masks[name] = load_array(folder / f"{subject}.nii.gz").astype(np.uint8)
    for name, folder in ET_ONLY_MODELS.items():
        masks[name] = (load_array(folder / f"{subject}.nii.gz") > 0).astype(np.uint8)
    current = load_array(CURRENT_ENSEMBLE_DIR / f"{subject}.nii.gz").astype(np.uint8)
    return gt, masks, current


def votes_for(masks: dict[str, np.ndarray], sources: tuple[str, ...], label: int) -> np.ndarray:
    votes = np.zeros(next(iter(masks.values())).shape, dtype=np.uint8)
    for source in sources:
        votes += (masks[source] == label).astype(np.uint8)
    return votes


def main() -> None:
    subjects = val_subjects()
    candidates = previous_candidates()
    class_totals: dict[str, list[float]] = {}
    model_rows: dict[str, list[dict[str, float]]] = {name: [] for name in ALL_CLASS_MODELS}
    model_rows["ET500_ResEncL"] = []
    model_rows["Current class ensemble"] = []

    for subject in subjects:
        gt, masks, current = load_case(subject)
        for name in ALL_CLASS_MODELS:
            model_rows[name].append(score_volume(masks[name], gt))
        et_scores = {metric: float("nan") for metric in METRIC_ORDER}
        et_scores["ET"] = dice_binary(masks["ET500_ResEncL"] == 1, gt == 1)
        model_rows["ET500_ResEncL"].append(et_scores)
        model_rows["Current class ensemble"].append(score_volume(current, gt))
        for class_name, items in candidates.items():
            label = CLASS_LABELS[class_name]
            gt_mask = gt == label
            for sources, rule in items:
                votes = votes_for(masks, sources, label)
                pred_mask = apply_rule(votes, rule, len(sources), gt_mask)
                key = f"{class_name}|{'+'.join(sources)}|{rule}"
                class_totals.setdefault(key, []).append(dice_binary(pred_mask, gt_mask))
        print(f"scored {subject}", flush=True)

    class_summary = []
    for key, values in class_totals.items():
        class_name, sources, rule = key.split("|")
        class_summary.append(
            {
                "class": class_name,
                "candidate": key,
                "sources": sources,
                "rule": rule,
                "mean_dsc": float(np.mean(values)),
            }
        )
    class_summary.sort(key=lambda row: (row["class"], -row["mean_dsc"], row["candidate"]))

    def top(class_name: str, deployable_only: bool, n: int = 8) -> list[dict]:
        rows = [row for row in class_summary if row["class"] == class_name]
        if deployable_only:
            rows = [row for row in rows if row["rule"] != "adaptive_ui"]
        return rows[:n]

    selected_specs = {
        "previous_adaptive_ui": {
            class_name: (PREVIOUS_ADAPTIVE[class_name], "adaptive_ui") for class_name in CLASS_LABELS
        },
        "best_deployable_per_class": {
            class_name: (tuple(top(class_name, True, 1)[0]["sources"].split("+")), top(class_name, True, 1)[0]["rule"])
            for class_name in CLASS_LABELS
        },
    }
    for rule_name, spec_name in (
        ("majority", "best_majority_per_class"),
        ("union", "best_union_per_class"),
        ("intersection", "best_intersection_per_class"),
        ("single", "best_single_per_class"),
    ):
        selected_specs[spec_name] = {}
        for class_name in CLASS_LABELS:
            rows = [row for row in class_summary if row["class"] == class_name and row["rule"] == rule_name]
            selected_specs[spec_name][class_name] = (tuple(rows[0]["sources"].split("+")), rows[0]["rule"])
    for rule in ("union", "intersection", "majority"):
        selected_specs[f"previous_sources_{rule}"] = {
            class_name: (PREVIOUS_ADAPTIVE[class_name], rule) for class_name in CLASS_LABELS
        }

    assembled = {name: [] for name in selected_specs}
    assembled["current_class_ensemble"] = []
    for subject in subjects:
        gt, masks, current = load_case(subject)
        assembled["current_class_ensemble"].append(score_volume(current, gt))
        for spec_name, spec in selected_specs.items():
            class_masks = {}
            for class_name, (sources, rule) in spec.items():
                votes = votes_for(masks, sources, CLASS_LABELS[class_name])
                class_masks[class_name] = apply_rule(votes, rule, len(sources), gt == CLASS_LABELS[class_name])
            assembled[spec_name].append(score_volume(assemble(class_masks), gt))
        print(f"assembled {subject}", flush=True)

    assembled_summary = []
    for name, rows in assembled.items():
        summary = mean_scores(rows)
        assembled_summary.append(
            {
                "ensemble": name,
                **summary,
                "mean_4class": float(np.mean([summary[k] for k in ("ET", "NET", "CC", "ED")])),
            }
        )
    assembled_summary.sort(key=lambda row: (-row["mean_4class"], -row["WT"], -row["ET"]))

    model_summary = []
    for name, rows in model_rows.items():
        if name == "ET500_ResEncL":
            model_summary.append({"model": name, "ET": float(np.mean([row["ET"] for row in rows]))})
            continue
        summary = mean_scores(rows)
        model_summary.append(
            {
                "model": name,
                **summary,
                "mean_4class": float(np.mean([summary[k] for k in ("ET", "NET", "CC", "ED")])),
            }
        )

    report = {
        "n_subjects": 52,
        "model_summary": model_summary,
        "top_class_rules": {name: top(name, False, 10) for name in CLASS_LABELS},
        "top_deployable_class_rules": {name: top(name, True, 10) for name in CLASS_LABELS},
        "assembled_summary": assembled_summary,
        "selected_specs": {
            name: {class_name: {"sources": list(sources), "rule": rule} for class_name, (sources, rule) in spec.items()}
            for name, spec in selected_specs.items()
        },
        "best_deployable_assembled": next(row for row in assembled_summary if row["ensemble"] != "previous_adaptive_ui"),
        "oracle_adaptive_assembled": next(row for row in assembled_summary if row["ensemble"] == "previous_adaptive_ui"),
    }
    # Prefer the best assembled deployable map, not merely the first non-oracle row after sorting.
    deployable = [row for row in assembled_summary if row["ensemble"] != "previous_adaptive_ui"]
    report["best_deployable_assembled"] = deployable[0]
    Path("/tmp/ensemble_rule_eval.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({
        "best_deployable_assembled": report["best_deployable_assembled"],
        "oracle_adaptive_assembled": report["oracle_adaptive_assembled"],
        "assembled_summary": assembled_summary,
        "best_deployable_spec": report["selected_specs"][report["best_deployable_assembled"]["ensemble"]]
        if report["best_deployable_assembled"]["ensemble"] in report["selected_specs"]
        else report["selected_specs"]["best_deployable_per_class"],
    }, indent=2))


if __name__ == "__main__":
    main()
