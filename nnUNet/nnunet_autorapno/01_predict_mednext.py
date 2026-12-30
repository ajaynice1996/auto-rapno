#!/usr/bin/env python3
"""Predict MedNeXt kernel-3 and kernel-5 models.

Use the same nnU-Net environment as the other pipeline scripts. This file
starts MedNeXt inference with nnUNet/mednext/.venv automatically.

    source ../.venv/bin/activate
    python 01_predict_mednext.py --subject BraTSPED_00005
    python 01_predict_mednext.py --subjects BraTSPED_00003 BraTSPED_00005
    python 01_predict_mednext.py --all

Input:
    nnUNet_raw/Dataset202_BraTS/imagesTs

Saved with the other models in nnUNet_results/Dataset202_BraTS:
    <trainer>/fold_2/predictions/<subject>.nii.gz
    <trainer>/fold_2/predictions_raw/<subject>.nii.gz
    <trainer>/fold_2/predictions_pp/<subject>.nii.gz
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import nibabel as nib
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
if str(NNUNET_ROOT) not in sys.path:
    sys.path.insert(0, str(NNUNET_ROOT))

CHANNEL_SUFFIXES = ("0000", "0001", "0002", "0003")
CLASS_LABELS = {"ET": 1, "NET": 2, "CC": 3, "ED": 4}
METRIC_ORDER = ("ET", "NET", "CC", "ED", "TC", "WT")
VAL_FILE = NNUNET_ROOT / "brain_tumor_reporting" / "VAL.TXT"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run MedNeXt models on one subject or several subjects."
    )
    parser.add_argument("--input", type=Path, default=None)
    selection = parser.add_mutually_exclusive_group(required=False)
    selection.add_argument("--subject")
    selection.add_argument("--subjects", nargs="+")
    selection.add_argument("--all", action="store_true")
    selection.add_argument("--val", action="store_true", help="Use the 52 validation subjects in VAL.TXT.")
    parser.add_argument("--model", action="append", choices=("mednext_kernel3", "mednext_kernel5"), default=[])
    parser.add_argument("--disable-tta", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--validate", action="store_true", help="Score predictions against labelsTr.")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--worker-model-dir", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--worker-input", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--worker-checkpoint", default="model_best", help=argparse.SUPPRESS)
    return parser.parse_args()


def normalize_subject_id(subject: str) -> str:
    subject = subject.removesuffix(".nii.gz")
    if subject.startswith("BraTSPED_"):
        suffix = subject.removeprefix("BraTSPED_")
        if suffix.isdigit():
            return f"BraTSPED_{int(suffix):05d}"
    return subject


def load_config():
    import config
    return config


def mednext_python() -> Path:
    # Keep the venv interpreter path. Resolving it follows the symlink to
    # /usr/bin/python and loses the MedNeXt packages.
    python = Path(load_config().MEDNEXT_PYTHON)
    if not python.is_file():
        raise FileNotFoundError(f"MedNeXt Python not found: {python}")
    return python


def mednext_models() -> list[dict]:
    models = [
        model for model in load_config().MODELS
        if model.get("framework", "").lower() == "mednext" and model.get("enabled", True)
    ]
    if not models:
        raise RuntimeError("No enabled MedNeXt models are configured in config.py")
    return models


def resolve_path(path: Path) -> Path:
    path = Path(path)
    if not path.is_absolute():
        path = NNUNET_ROOT / path
    return path.resolve()


def resolve_input_dir(args: argparse.Namespace) -> Path:
    path = args.input if args.input is not None else Path(load_config().INPUT_SUBFOLDER)
    return resolve_path(path)


def val_subjects() -> list[str]:
    return re.findall(r"BraTSPED_\d+", VAL_FILE.read_text())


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
            print(f"Skipping {subject}; missing channels: {missing}")
        else:
            complete[subject] = channels
    return complete


def select_cases(cases: dict[str, dict[str, Path]], args: argparse.Namespace) -> dict[str, dict[str, Path]]:
    if args.subject:
        requested = [normalize_subject_id(args.subject)]
    elif args.subjects:
        requested = [normalize_subject_id(subject) for subject in args.subjects]
    elif args.val:
        requested = val_subjects()
    else:
        requested = sorted(cases)

    selected = {subject: cases[subject] for subject in requested if subject in cases}
    missing = [subject for subject in requested if subject not in selected]
    if missing:
        raise RuntimeError(f"Missing complete four-channel inputs: {missing}")
    if not selected:
        raise RuntimeError("No valid subjects were selected.")
    return selected


def selected_models(args: argparse.Namespace) -> list[dict]:
    available = {model["key"]: model for model in mednext_models()}
    requested = args.model or list(available)
    unknown = [key for key in requested if key not in available]
    if unknown:
        raise RuntimeError(f"Unknown MedNeXt model keys: {unknown}")
    return [available[key] for key in requested]


def fold_dir(model: dict) -> Path:
    return resolve_path(Path(model["model_dir"])) / f"fold_{int(model.get('folds', (2,))[0])}"


def output_dirs(model: dict) -> tuple[Path, Path, Path]:
    root = fold_dir(model)
    return root / "predictions_raw", root / "predictions_pp", root / "predictions"


def validate_model(model: dict) -> Path:
    model_dir = resolve_path(Path(model["model_dir"]))
    fold = int(model.get("folds", (2,))[0])
    checkpoint = model.get("checkpoint", "model_best")
    required = [
        model_dir / "plans.pkl",
        model_dir / f"fold_{fold}" / f"{checkpoint}.model",
        model_dir / f"fold_{fold}" / f"{checkpoint}.model.pkl",
        model_dir / f"fold_{fold}" / "postprocessing.json",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing MedNeXt files:\n" + "\n".join(missing))
    return model_dir


def prepare_input_folder(cases: dict[str, dict[str, Path]], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for subject, channels in cases.items():
        for channel, source in channels.items():
            target = folder / f"{subject}_{channel}.nii.gz"
            if target.exists() or target.is_symlink():
                target.unlink()
            target.symlink_to(source)


def dice_binary(pred: np.ndarray, gt: np.ndarray) -> float:
    denominator = int(pred.sum()) + int(gt.sum())
    if denominator == 0:
        return 1.0
    return float(2 * np.count_nonzero(pred & gt) / denominator)


def score_volume(pred: np.ndarray, gt: np.ndarray) -> dict[str, float]:
    scores = {name: dice_binary(pred == label, gt == label) for name, label in CLASS_LABELS.items()}
    scores["TC"] = dice_binary(np.isin(pred, [1, 2, 3]), np.isin(gt, [1, 2, 3]))
    scores["WT"] = dice_binary(pred > 0, gt > 0)
    return scores


def load_label(path: Path) -> np.ndarray:
    return np.asanyarray(nib.load(str(path)).dataobj).astype(np.uint8)


def mean_scores(rows: list[dict[str, float]]) -> dict[str, float]:
    return {name: float(np.mean([row[name] for row in rows])) for name in METRIC_ORDER}


def configure_mednext_env() -> None:
    config = load_config()
    os.environ["nnUNet_raw_data_base"] = str(Path(config.MEDNEXT_ROOT))
    os.environ["nnUNet_preprocessed"] = str(Path(config.MEDNEXT_ROOT) / "nnUNet_preprocessed")
    os.environ["RESULTS_FOLDER"] = str(Path(config.MEDNEXT_ROOT) / "nnUNet_results")
    mednext_root = str(Path(config.MEDNEXT_ROOT))
    current = os.environ.get("PYTHONPATH", "")
    if mednext_root not in current.split(os.pathsep):
        os.environ["PYTHONPATH"] = mednext_root + (os.pathsep + current if current else "")
        if mednext_root not in sys.path:
            sys.path.insert(0, mednext_root)


def run_worker(args: argparse.Namespace) -> None:
    configure_mednext_env()
    model = {
        "model_dir": args.worker_model_dir,
        "folds": (2,),
        "checkpoint": args.worker_checkpoint,
    }
    predict_model(model, args.worker_input.resolve(), args.disable_tta)


def launch_worker(model: dict, input_dir: Path, disable_tta: bool) -> None:
    python = mednext_python()
    env = os.environ.copy()
    config = load_config()
    env["nnUNet_raw_data_base"] = str(Path(config.MEDNEXT_ROOT))
    env["nnUNet_preprocessed"] = str(Path(config.MEDNEXT_ROOT) / "nnUNet_preprocessed")
    env["RESULTS_FOLDER"] = str(Path(config.MEDNEXT_ROOT) / "nnUNet_results")
    env["PYTHONPATH"] = str(Path(config.MEDNEXT_ROOT)) + os.pathsep + env.get("PYTHONPATH", "")
    command = [
        str(python),
        str(Path(__file__).resolve()),
        "--worker",
        "--worker-model-dir",
        str(validate_model(model)),
        "--worker-input",
        str(input_dir),
        "--worker-checkpoint",
        model.get("checkpoint", "model_best"),
    ]
    if disable_tta:
        command.append("--disable-tta")
    print("inference python:", python)
    subprocess.run(command, check=True, env=env)


def predict_model(model: dict, input_dir: Path, disable_tta: bool) -> None:
    import multiprocessing as mp

    try:
        mp.set_start_method("fork", force=True)
    except RuntimeError:
        pass

    import torch
    import torch.nn.functional as F
    from nnunet_mednext.inference.predict import predict_from_folder
    from nnunet_mednext.postprocessing.connected_components import load_postprocessing, load_remove_save
    from nnunet_mednext.utilities import nd_softmax

    def softmax_helper(logits):
        return F.softmax(logits, 1)

    nd_softmax.softmax_helper = softmax_helper
    original_load = torch.load

    def load_checkpoint(*load_args, **load_kwargs):
        load_kwargs.setdefault("weights_only", False)
        return original_load(*load_args, **load_kwargs)

    torch.load = load_checkpoint

    model_dir = validate_model(model)
    fold = int(model.get("folds", (2,))[0])
    checkpoint = model.get("checkpoint", "model_best")
    raw_dir, pp_dir, pred_dir = output_dirs(model)
    raw_dir.mkdir(parents=True, exist_ok=True)
    pp_dir.mkdir(parents=True, exist_ok=True)
    pred_dir.mkdir(parents=True, exist_ok=True)

    predict_from_folder(
        str(model_dir),
        str(input_dir),
        str(raw_dir),
        [fold],
        False,
        2,
        2,
        None,
        0,
        1,
        not disable_tta,
        overwrite_existing=True,
        checkpoint_name=checkpoint,
        disable_postprocessing=True,
    )

    pp_file = model_dir / f"fold_{fold}" / "postprocessing.json"
    for_which_classes, min_valid_obj_size = load_postprocessing(str(pp_file))
    requested = sorted(
        path.name.removesuffix("_0000.nii.gz")
        for path in input_dir.glob("*_0000.nii.gz")
    )
    written = []
    for subject in requested:
        raw_path = raw_dir / f"{subject}.nii.gz"
        if not raw_path.is_file():
            raise FileNotFoundError(f"Missing raw MedNeXt prediction: {raw_path}")
        pp_path = pp_dir / raw_path.name
        shutil.copy2(raw_path, pp_path)
        load_remove_save(str(pp_path), str(pp_path), for_which_classes, min_valid_obj_size)
        shutil.copy2(pp_path, pred_dir / raw_path.name)
        written.append(raw_path.name)
    print(json.dumps({"model_dir": str(model_dir), "n": len(written), "files": written}))


def evaluate_model(model: dict, subjects: list[str]) -> dict:
    label_dir = resolve_path(Path(load_config().GROUND_TRUTH_FOLDER))
    raw_dir, pp_dir, _ = output_dirs(model)
    rows = []
    for subject in subjects:
        gt_path = label_dir / f"{subject}.nii.gz"
        if not gt_path.is_file():
            continue
        gt = load_label(gt_path)
        raw_scores = score_volume(load_label(raw_dir / f"{subject}.nii.gz"), gt)
        pp_scores = score_volume(load_label(pp_dir / f"{subject}.nii.gz"), gt)
        rows.append({"subject": subject, "raw": raw_scores, "pp": pp_scores})

    summary = {
        "model": model["key"],
        "n_subjects": len(rows),
        "raw_mean_dsc": mean_scores([row["raw"] for row in rows]) if rows else {},
        "pp_mean_dsc": mean_scores([row["pp"] for row in rows]) if rows else {},
        "cases": rows,
    }
    fold = fold_dir(model)
    (fold / "evaluation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    csv_path = fold / "evaluation_summary.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["subject", "map", *METRIC_ORDER])
        for row in rows:
            writer.writerow([row["subject"], "raw", *[f"{row['raw'][name]:.6f}" for name in METRIC_ORDER]])
            writer.writerow([row["subject"], "pp", *[f"{row['pp'][name]:.6f}" for name in METRIC_ORDER]])
        if rows:
            writer.writerow(["mean", "raw", *[f"{summary['raw_mean_dsc'][name]:.6f}" for name in METRIC_ORDER]])
            writer.writerow(["mean", "pp", *[f"{summary['pp_mean_dsc'][name]:.6f}" for name in METRIC_ORDER]])
    print(json.dumps({
        "model": model["key"],
        "n_subjects": summary["n_subjects"],
        "raw_mean_dsc": summary["raw_mean_dsc"],
        "pp_mean_dsc": summary["pp_mean_dsc"],
        "saved": str(csv_path),
    }, indent=2))
    return summary


def main() -> None:
    args = parse_args()
    if args.worker:
        run_worker(args)
        return
    if not (args.subject or args.subjects or args.val or args.all):
        raise RuntimeError("Select subjects with --subject, --subjects, --val, or --all.")

    input_dir = resolve_input_dir(args)
    if not input_dir.is_dir():
        raise FileNotFoundError(f"Input folder not found: {input_dir}")
    cases = select_cases(discover_cases(input_dir), args)
    models = selected_models(args)

    print("MedNeXt prediction")
    print("launcher python:", sys.executable)
    print("inference python:", mednext_python())
    print("input:", input_dir)
    print("subjects:", list(cases))
    for model in models:
        model_dir = validate_model(model)
        raw_dir, pp_dir, pred_dir = output_dirs(model)
        print(f"OK {model['key']}: {model_dir}")
        print(f"  predictions -> {pred_dir}")
        print(f"  raw -> {raw_dir}")
        print(f"  pp  -> {pp_dir}")
    if args.dry_run:
        return

    summaries = []
    with tempfile.TemporaryDirectory(prefix="mednext_input_") as tmp:
        staged = Path(tmp)
        prepare_input_folder(cases, staged)
        for model in models:
            print(f"Running {model['key']}")
            launch_worker(model, staged, args.disable_tta)
            if args.validate or args.val:
                summaries.append(evaluate_model(model, list(cases)))

    summary_path = Path(load_config().MEDNEXT_LOCAL_RESULTS) / "mednext_prediction_summary.json"
    summary_path.write_text(
        json.dumps(
            {
                "subjects": list(cases),
                "models": [model["key"] for model in models],
                "evaluation": [
                    {
                        "model": item["model"],
                        "n_subjects": item["n_subjects"],
                        "raw_mean_dsc": item["raw_mean_dsc"],
                        "pp_mean_dsc": item["pp_mean_dsc"],
                    }
                    for item in summaries
                ],
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print("Wrote", summary_path)


if __name__ == "__main__":
    main()
