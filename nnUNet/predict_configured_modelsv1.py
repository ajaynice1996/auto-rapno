#!/usr/bin/env python3
"""
Run independent predictions for configured Dataset202_BraTS models.

Supports:
  --subject BraTSPED_00003
  --subjects BraTSPED_00003 BraTSPED_00005
  --all

Each model writes to:
  nnUNet_results/Dataset202_BraTS/<model_dir>/fold_2/predictions/

The script uses nnUNetPredictor.initialize_from_trained_model_folder so the
actual model directory is passed directly. This supports custom folder names
that do not follow the standard Trainer__Plans__Configuration convention.

Errors are caught per model; the next model is still attempted.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import traceback
from pathlib import Path

from config import DATASET_NAME, MODELS, OUTPUT_FOLDER_NAME

CHANNELS = ("0000", "0001", "0002", "0003")
FILE_PATTERN = re.compile(r"^(?P<case>.+)_(?P<channel>000[0-3])\.nii\.gz$")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Predict selected BraTS-PED subjects using every enabled model in config.py."
    )
    parser.add_argument("--input", required=True, type=Path,
                        help="Folder containing CASE_0000.nii.gz through CASE_0003.nii.gz.")
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subject", help="One case ID, e.g. BraTSPED_00003.")
    selection.add_argument("--subjects", nargs="+", help="One or more case IDs.")
    selection.add_argument("--all", action="store_true",
                           help="All complete subjects found in the input folder.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parent,
                        help="Repository root containing nnUNet_results.")
    parser.add_argument("--device", choices=("cuda", "cpu", "mps"), default="cuda")
    parser.add_argument("--npp", type=int, default=2,
                        help="Preprocessing workers per model (default: 2).")
    parser.add_argument("--nps", type=int, default=2,
                        help="Segmentation export workers per model (default: 2).")
    parser.add_argument("--model", action="append", default=[],
                        help="Optional config model key; repeat to restrict models.")
    parser.add_argument("--checkpoint", default=None,
                        help="Override checkpoint for every model, e.g. checkpoint_final.pth.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Validate inputs/model folders and print intended runs without inference.")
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


def main():
    args = parse_args()
    repo_root = args.repo_root.expanduser().resolve()
    input_dir = args.input.expanduser().resolve()
    results_dir = repo_root / "nnUNet_results" / DATASET_NAME

    if not input_dir.is_dir():
        sys.exit(f"ERROR: Input folder does not exist: {input_dir}")
    if not results_dir.is_dir():
        sys.exit(f"ERROR: Model results folder does not exist: {results_dir}")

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
    print(f"Models ({len(configured_models)}): " +
          ", ".join(m["key"] for m in configured_models))
    print(f"Device: {args.device}")
    print("==================================================")

    # Lazy import means dry-run can validate configuration even if the
    # nnU-Net Python package is not available in the current interpreter.
    predictor_class = None
    if not args.dry_run:
        try:
            from nnunetv2.inference.predict_from_raw_data import nnUNetPredictor
            predictor_class = nnUNetPredictor
        except Exception as exc:
            sys.exit(
                "Could not import nnUNetPredictor. Activate the environment "
                "containing nnU-Net v2 and the custom trainer packages.\n"
                f"Import error: {exc}"
            )

    results = []
    for index, model in enumerate(configured_models, start=1):
        key = model["key"]
        display_name = model.get("display_name", key)
        model_dir = results_dir / model["model_dir"]
        folds = tuple(model.get("folds", (2,)))
        checkpoint_setting = args.checkpoint or model.get("checkpoint", "auto")
        output_dir = model_dir / f"fold_{folds[0]}" / OUTPUT_FOLDER_NAME

        print(f"\n[{index}/{len(configured_models)}] {display_name} ({key})")
        try:
            if not model_dir.is_dir():
                raise FileNotFoundError(f"Model directory not found: {model_dir}")

            for filename in ("dataset.json", "plans.json"):
                if not (model_dir / filename).is_file():
                    raise FileNotFoundError(f"Required model file missing: {model_dir / filename}")

            for fold in folds:
                fold_dir = model_dir / f"fold_{fold}"
                if not fold_dir.is_dir():
                    raise FileNotFoundError(f"Fold directory missing: {fold_dir}")

            # Resolve "auto" independently for each fold. Prefer best, then final.
            checkpoints_by_fold = {}
            for fold in folds:
                fold_dir = model_dir / f"fold_{fold}"
                if checkpoint_setting == "auto":
                    candidates = ("checkpoint_best.pth", "checkpoint_final.pth")
                    chosen = next((name for name in candidates
                                   if (fold_dir / name).is_file()), None)
                    if chosen is None:
                        raise FileNotFoundError(
                            f"No checkpoint_best.pth or checkpoint_final.pth in {fold_dir}"
                        )
                else:
                    chosen = checkpoint_setting
                    if not (fold_dir / chosen).is_file():
                        raise FileNotFoundError(f"Checkpoint missing: {fold_dir / chosen}")
                checkpoints_by_fold[fold] = chosen

            # nnUNetPredictor accepts one checkpoint name for the selected folds.
            unique_checkpoints = set(checkpoints_by_fold.values())
            if len(unique_checkpoints) != 1:
                raise RuntimeError(
                    "Selected folds use different checkpoint filenames; "
                    f"cannot initialize them together: {checkpoints_by_fold}"
                )
            checkpoint = next(iter(unique_checkpoints))
            output_dir.mkdir(parents=True, exist_ok=True)

            input_files = [
                [str(cases[case][channel]) for channel in CHANNELS]
                for case in selected_cases
            ]
            output_files = [str(output_dir / f"{case}.nii.gz") for case in selected_cases]

            print(f"  Model folder: {model_dir}")
            print(f"  Folds       : {folds}")
            print(f"  Checkpoint  : {checkpoint}")
            print(f"  Output      : {output_dir}")

            if args.dry_run:
                print("  DRY RUN: validation passed; inference not started.")
                results.append({"model": key, "status": "DRY_RUN", "output": str(output_dir)})
                continue

            import torch
            device = torch.device(args.device)
            predictor = predictor_class(
                tile_step_size=0.5,
                use_gaussian=True,
                use_mirroring=True,
                perform_everything_on_device=(args.device == "cuda"),
                device=device,
                verbose=True,
                verbose_preprocessing=False,
                allow_tqdm=True,
            )
            predictor.initialize_from_trained_model_folder(
                str(model_dir),
                use_folds=folds,
                checkpoint_name=checkpoint,
            )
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

            missing_outputs = [case for case in selected_cases
                               if not (output_dir / f"{case}.nii.gz").is_file()]
            if missing_outputs:
                raise RuntimeError("Prediction returned but output(s) missing: " +
                                   ", ".join(missing_outputs))

            print("  SUCCESS: all selected subjects predicted.")
            results.append({"model": key, "status": "SUCCESS", "output": str(output_dir)})

        except Exception as exc:
            print(f"  ERROR: {type(exc).__name__}: {exc}")
            print("  Continuing with the next model...")
            results.append({
                "model": key,
                "status": "FAILED",
                "error": f"{type(exc).__name__}: {exc}",
                "output": str(output_dir),
            })
            # Do not print the entire traceback by default; uncomment for debugging:
            # traceback.print_exc()

    report_path = results_dir / "batch_prediction_summary.json"
    try:
        report_path.write_text(json.dumps({
            "dataset": DATASET_NAME,
            "input_dir": str(input_dir),
            "subjects": selected_cases,
            "results": results,
        }, indent=2))
        print(f"\nSummary report: {report_path}")
    except Exception as exc:
        print(f"Could not write summary report: {exc}")

    print("\n================ SUMMARY ================")
    for item in results:
        print(f"{item['status']:8s}  {item['model']}")
        if item.get("error"):
            print(f"          {item['error']}")
        if item.get("output"):
            print(f"          {item['output']}")
    print("==========================================")


if __name__ == "__main__":
    main()
