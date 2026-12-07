#!/usr/bin/env python3
"""
Run independent predictions for configured Dataset202_BraTS models.

Supports one subject, selected subjects, or all subjects:
  --subject BraTSPED_00003
  --subjects BraTSPED_00003 BraTSPED_00005
  --all

Framework routing:
  * framework="nnunetv2": nnUNetPredictor Python API
  * framework="mednext": legacy nnunet_mednext.inference.predict_simple CLI

Predictions are written to:
  <model_dir>/fold_<fold>/predictions/

A failure in one model does not prevent subsequent models from running.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

from config import (
    DATASET_NAME,
    MODELS,
    OUTPUT_FOLDER_NAME,
    NNUNET_RESULTS_ROOT,
    MEDNEXT_ROOT,
    MEDNEXT_RESULTS_ROOT,
)

CHANNELS = ("0000", "0001", "0002", "0003")
FILE_PATTERN = re.compile(r"^(?P<case>.+)_(?P<channel>000[0-3])\.nii\.gz$")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Predict selected BraTS-PED subjects using configured nnU-Net and MedNeXt models."
    )
    parser.add_argument("--input", required=True, type=Path,
                        help="Folder containing CASE_0000.nii.gz through CASE_0003.nii.gz.")
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subject", help="One case ID, e.g. BraTSPED_00003.")
    selection.add_argument("--subjects", nargs="+", help="One or more case IDs.")
    selection.add_argument("--all", action="store_true",
                           help="All complete subjects found in the input folder.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent,
                        help="nnUNet repository root; used for the summary report.")
    parser.add_argument("--device", choices=("cuda", "cpu", "mps"), default="cuda",
                        help="Device for nnU-Net v2. Legacy MedNeXt uses its own CUDA/device handling.")
    parser.add_argument("--npp", type=int, default=2, help="Preprocessing workers.")
    parser.add_argument("--nps", type=int, default=2, help="Segmentation export workers.")
    parser.add_argument("--model", action="append", default=[],
                        help="Optional model key; repeat to select multiple models.")
    parser.add_argument("--checkpoint", default=None,
                        help="Override checkpoint for every selected model.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Validate paths/checkpoints and show commands without inference.")
    parser.add_argument("--mednext-python", default=sys.executable,
                        help="Python executable from the MedNeXt environment.")
    parser.add_argument("--mednext-module", default="nnunet_mednext.inference.predict_simple",
                        help="MedNeXt inference module.")
    parser.add_argument("--disable-tta", action="store_true",
                        help="Disable test-time mirroring for both frameworks.")
    return parser.parse_args()


def discover_cases(input_dir: Path):
    cases = {}
    for path in input_dir.glob("*.nii.gz"):
        match = FILE_PATTERN.match(path.name)
        if match:
            cases.setdefault(match.group("case"), {})[match.group("channel")] = path.resolve()
    return cases


def select_cases(args, cases):
    if args.subject:
        selected = [args.subject.removesuffix(".nii.gz")]
    elif args.subjects:
        selected = [s.removesuffix(".nii.gz") for s in args.subjects]
    else:
        selected = sorted(cases)

    if not selected:
        raise ValueError("No subjects found in the input directory.")
    if len(selected) != len(set(selected)):
        raise ValueError("Duplicate subject IDs were supplied.")

    for case in selected:
        if case not in cases:
            raise FileNotFoundError(f"Subject {case} was not found in {args.input}")
        missing = [ch for ch in CHANNELS if ch not in cases[case]]
        if missing:
            raise ValueError(f"{case} is missing modality channel(s): {', '.join(missing)}")
    return selected


def checkpoint_for_model(model, fold, override):
    setting = override or model.get("checkpoint", "auto")
    fold_dir = Path(model["model_dir"]) / f"fold_{fold}"

    if model.get("framework", "nnunetv2") == "mednext":
        if setting == "auto":
            candidates = ("model_best", "model_final_checkpoint", "model_latest")
            for name in candidates:
                if (fold_dir / f"{name}.model").is_file():
                    return name
            raise FileNotFoundError(f"No MedNeXt .model checkpoint found in {fold_dir}")
        # Legacy MedNeXt checkpoint argument is a basename, usually without extension.
        basename = setting.removesuffix(".model")
        if not (fold_dir / f"{basename}.model").is_file():
            raise FileNotFoundError(f"MedNeXt checkpoint missing: {fold_dir / (basename + '.model')}")
        return basename

    if setting == "auto":
        candidates = ("checkpoint_best.pth", "checkpoint_final.pth")
        for name in candidates:
            if (fold_dir / name).is_file():
                return name
        raise FileNotFoundError(f"No checkpoint_best.pth or checkpoint_final.pth in {fold_dir}")
    if not (fold_dir / setting).is_file():
        raise FileNotFoundError(f"Checkpoint missing: {fold_dir / setting}")
    return setting


def stage_selected_subjects(cases, selected_cases, destination: Path):
    """Create a small input folder containing only selected subjects (symlinks)."""
    destination.mkdir(parents=True, exist_ok=True)
    for case in selected_cases:
        for channel in CHANNELS:
            source = cases[case][channel]
            target = destination / source.name
            if not target.exists():
                target.symlink_to(source)


def run_nnunetv2(model, selected_cases, cases, output_dir, checkpoint, args):
    from nnunetv2.inference.predict_from_raw_data import nnUNetPredictor
    import torch

    folds = tuple(model.get("folds", (2,)))
    device = torch.device(args.device)
    predictor = nnUNetPredictor(
        tile_step_size=0.5,
        use_gaussian=True,
        use_mirroring=not args.disable_tta,
        perform_everything_on_device=(args.device == "cuda"),
        device=device,
        verbose=True,
        verbose_preprocessing=False,
        allow_tqdm=True,
    )
    predictor.initialize_from_trained_model_folder(
        str(model["model_dir"]),
        use_folds=folds,
        checkpoint_name=checkpoint,
    )
    input_files = [[str(cases[case][ch]) for ch in CHANNELS] for case in selected_cases]
    predictor.predict_from_files(
        input_files,
        str(output_dir),
        save_probabilities=False,
        overwrite=True,
        num_processes_preprocessing=args.npp,
        num_processes_segmentation_export=args.nps,
        folder_with_segs_from_prev_stage=None,
        num_parts=1,
        part_id=0,
    )


def run_mednext(model, selected_cases, cases, output_dir, checkpoint, args):
    """
    MedNeXt v1's folder predictor discovers inputs from a directory, so stage
    only the requested cases into a temporary folder before invoking it.
    """
    folds = tuple(model.get("folds", (2,)))
    if len(folds) != 1:
        raise ValueError("This MedNeXt adapter currently expects exactly one fold per model.")
    fold = folds[0]

    model_dir = Path(model["model_dir"]).resolve()
    task = model["task"]
    trainer = model["trainer"]
    plans = model["plans"]

    # MedNeXt's legacy path resolver expects:
    # RESULTS_FOLDER/nnUNet/3d_fullres/TASK/TRAINER__PLANS
    expected_model_dir = (
        Path(MEDNEXT_RESULTS_ROOT).resolve()
        / "nnUNet" / "3d_fullres" / task
        / f"{trainer}__{plans}"
    )
    if model_dir != expected_model_dir:
        raise RuntimeError(
            "Configured MedNeXt model_dir does not match the legacy framework's "
            f"expected model path.\nConfigured: {model_dir}\nExpected: {expected_model_dir}"
        )

    with tempfile.TemporaryDirectory(prefix=f"{model['key']}_input_") as temp:
        staged_input = Path(temp) / "imagesTs"
        stage_selected_subjects(cases, selected_cases, staged_input)

        env = os.environ.copy()
        env["RESULTS_FOLDER"] = str(Path(MEDNEXT_RESULTS_ROOT).resolve())
        env["nnUNet_results"] = str(Path(MEDNEXT_RESULTS_ROOT).resolve())
        env["PYTHONPATH"] = str(MEDNEXT_ROOT) + os.pathsep + env.get("PYTHONPATH", "")

        command = [
            args.mednext_python, "-m", args.mednext_module,
            "-i", str(staged_input),
            "-o", str(output_dir),
            "-t", str(task),
            "-tr", str(trainer),
            "-p", str(plans),
            "-m", "3d_fullres",
            "-f", str(fold),
            "-chk", checkpoint,
            "--num_threads_preprocessing", str(args.npp),
            "--num_threads_nifti_save", str(args.nps),
            "--overwrite_existing",
        ]
        if args.disable_tta:
            command.append("--disable_tta")

        print("  MedNeXt command: " + shlex.join(command))
        if args.dry_run:
            return
        subprocess.run(command, cwd=str(MEDNEXT_ROOT), env=env, check=True)


def main():
    args = parse_args()
    repo_root = args.repo_root.expanduser().resolve()
    input_dir = args.input.expanduser().resolve()

    if not input_dir.is_dir():
        sys.exit(f"ERROR: Input folder does not exist: {input_dir}")

    cases = discover_cases(input_dir)
    try:
        selected_cases = select_cases(args, cases)
    except Exception as exc:
        sys.exit(f"ERROR selecting subjects: {exc}")

    configured_models = [m for m in MODELS if m.get("enabled", True)]
    if args.model:
        requested = set(args.model)
        configured_models = [m for m in configured_models if m["key"] in requested]
        missing = requested - {m["key"] for m in configured_models}
        if missing:
            sys.exit("Unknown or disabled model key(s): " + ", ".join(sorted(missing)))
    if not configured_models:
        sys.exit("No enabled models selected in config.py.")

    print("\n============== MODEL PREDICTION RUN ==============")
    print(f"Input: {input_dir}")
    print(f"Subjects ({len(selected_cases)}): {', '.join(selected_cases)}")
    print(f"Models ({len(configured_models)}): " + ", ".join(m["key"] for m in configured_models))
    print(f"nnU-Net v2 device: {args.device}")
    print("==================================================")

    results = []
    for index, model in enumerate(configured_models, start=1):
        key = model["key"]
        framework = model.get("framework", "nnunetv2").lower()
        display_name = model.get("display_name", key)
        model_dir = Path(model["model_dir"]).expanduser().resolve()
        folds = tuple(model.get("folds", (2,)))
        output_dir = model_dir / f"fold_{folds[0]}" / OUTPUT_FOLDER_NAME

        print(f"\n[{index}/{len(configured_models)}] {display_name} ({key}; {framework})")
        try:
            if framework not in ("nnunetv2", "mednext"):
                raise ValueError(f"Unsupported framework '{framework}' in config.py")
            if not model_dir.is_dir():
                raise FileNotFoundError(f"Model directory not found: {model_dir}")
            if not folds:
                raise ValueError("No folds configured.")

            for fold in folds:
                fold_dir = model_dir / f"fold_{fold}"
                if not fold_dir.is_dir():
                    raise FileNotFoundError(f"Fold directory missing: {fold_dir}")

            if framework == "nnunetv2":
                for filename in ("dataset.json", "plans.json"):
                    if not (model_dir / filename).is_file():
                        raise FileNotFoundError(f"Required model file missing: {model_dir / filename}")
                checkpoint = checkpoint_for_model(model, folds[0], args.checkpoint)
                # The nnU-Net v2 predictor receives a single checkpoint filename for all folds.
                for fold in folds[1:]:
                    other = checkpoint_for_model(model, fold, args.checkpoint)
                    if other != checkpoint:
                        raise RuntimeError("Selected folds use different checkpoint filenames.")
            else:
                if not (MEDNEXT_ROOT / "nnunet_mednext" / "inference" / "predict_simple.py").is_file():
                    raise FileNotFoundError(f"MedNeXt inference module not found under {MEDNEXT_ROOT}")
                checkpoint = checkpoint_for_model(model, folds[0], args.checkpoint)

            output_dir.mkdir(parents=True, exist_ok=True)
            print(f"  Model folder: {model_dir}")
            print(f"  Folds       : {folds}")
            print(f"  Checkpoint  : {checkpoint}")
            print(f"  Output      : {output_dir}")

            if framework == "nnunetv2":
                if args.dry_run:
                    print("  DRY RUN: nnU-Net v2 validation passed.")
                else:
                    run_nnunetv2(model, selected_cases, cases, output_dir, checkpoint, args)
            else:
                run_mednext(model, selected_cases, cases, output_dir, checkpoint, args)

            missing_outputs = [
                case for case in selected_cases
                if not (output_dir / f"{case}.nii.gz").is_file()
            ]
            if args.dry_run:
                status = "DRY_RUN"
            elif missing_outputs:
                raise RuntimeError("Prediction finished but output(s) missing: " + ", ".join(missing_outputs))
            else:
                status = "SUCCESS"

            print(f"  {status}: " + ("validation passed." if status == "DRY_RUN" else "all selected subjects predicted."))
            results.append({
                "model": key, "framework": framework, "status": status,
                "subjects": selected_cases, "output": str(output_dir),
                "checkpoint": checkpoint, "folds": list(folds),
            })

        except Exception as exc:
            print(f"  ERROR: {type(exc).__name__}: {exc}")
            print("  Continuing with the next model...")
            results.append({
                "model": key, "framework": framework, "status": "FAILED",
                "subjects": selected_cases,
                "error": f"{type(exc).__name__}: {exc}",
                "output": str(output_dir),
            })
            if os.environ.get("SHOW_TRACEBACK") == "1":
                traceback.print_exc()

    report_dir = repo_root / "nnUNet_results" / DATASET_NAME
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / "batch_prediction_summary.json"
    report_path.write_text(json.dumps({
        "dataset": DATASET_NAME,
        "input_dir": str(input_dir),
        "subjects": selected_cases,
        "results": results,
    }, indent=2))

    print(f"\nSummary report: {report_path}")
    print("\n================ SUMMARY ================")
    for item in results:
        print(f"{item['status']:8s}  {item['model']} [{item['framework']}]")
        if item.get("error"):
            print(f"          {item['error']}")
        print(f"          {item['output']}")
    print("==========================================")


if __name__ == "__main__":
    main()
