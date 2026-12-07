#!/usr/bin/env python3
"""
Run nnU-Net v2 inference with a saved Dataset202_BraTS fold_2 model.

Select cases with exactly one of:
  --subject BraTSPED_00001
  --subjects BraTSPED_00001 BraTSPED_00002
  --all

Input folder must contain four channels per case:
  CASE_0000.nii.gz (T1n)
  CASE_0001.nii.gz (T1c)
  CASE_0002.nii.gz (T2f)
  CASE_0003.nii.gz (T2w)

Default output:
  nnUNet_results/Dataset202_BraTS/
    nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/
      fold_2/predictions/
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


CHANNELS = ("0000", "0001", "0002", "0003")
FILE_PATTERN = re.compile(r"^(?P<case>.+)_(?P<channel>000[0-3])\.nii\.gz$")


def normalize_subject(subject: str) -> str:
    """Accept either a bare case ID or a NIfTI filename."""
    subject = subject.strip()
    if subject.endswith(".nii.gz"):
        subject = subject[:-7]
    return subject


def parse_args():
    parser = argparse.ArgumentParser(
        description="Predict selected BraTS-PED subjects using the saved nnU-Net fold_2 model."
    )
    parser.add_argument(
        "--input", required=True, type=Path,
        help="Folder containing the four modality NIfTI files for each subject.",
    )

    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument(
        "--subject", type=str,
        help="Predict one subject, e.g. BraTSPED_00001.",
    )
    selection.add_argument(
        "--subjects", nargs="+", type=str,
        help="Predict multiple subjects, e.g. --subjects BraTSPED_00001 BraTSPED_00002.",
    )
    selection.add_argument(
        "--all", action="store_true",
        help="Predict every complete subject found in the input folder.",
    )

    parser.add_argument(
        "--repo-root", type=Path, default=Path(__file__).resolve().parent,
        help="Repository root containing nnUNet_results/ (default: script directory).",
    )
    parser.add_argument(
        "--output", type=Path, default=None,
        help="Output folder (default: model fold_2/predictions).",
    )
    parser.add_argument(
        "--device", choices=("cuda", "cpu", "mps"), default="cuda",
        help="Inference device (default: cuda).",
    )
    parser.add_argument(
        "--checkpoint", default="auto",
        help="Checkpoint filename or 'auto' (prefers checkpoint_best.pth, then checkpoint_final.pth).",
    )
    parser.add_argument("--npp", type=int, default=2, help="Preprocessing workers.")
    parser.add_argument("--nps", type=int, default=2, help="Export workers.")
    parser.add_argument(
        "--continue-prediction", action="store_true",
        help="Continue an interrupted run and retain completed predictions.",
    )
    return parser.parse_args()


def discover_input_cases(input_dir: Path):
    """Return {case_id: {channel: filepath}} for correctly named input files."""
    cases = {}
    for file in input_dir.glob("*.nii.gz"):
        match = FILE_PATTERN.match(file.name)
        if match:
            case_id = match.group("case")
            channel = match.group("channel")
            cases.setdefault(case_id, {})[channel] = file.resolve()
    return cases


def main():
    args = parse_args()

    input_dir = args.input.expanduser().resolve()
    repo_root = args.repo_root.expanduser().resolve()

    if not input_dir.is_dir():
        sys.exit(f"ERROR: Input directory does not exist: {input_dir}")

    results_root = repo_root / "nnUNet_results"
    model_dir = (
        results_root / "Dataset202_BraTS"
        / "nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres"
    )
    fold_dir = model_dir / "fold_2"

    if not fold_dir.is_dir():
        sys.exit(f"ERROR: Model fold directory does not exist: {fold_dir}")
    for metadata_file in ("dataset.json", "plans.json"):
        if not (model_dir / metadata_file).is_file():
            sys.exit(f"ERROR: Missing model metadata: {model_dir / metadata_file}")

    if args.checkpoint == "auto":
        checkpoint_candidates = ("checkpoint_best.pth", "checkpoint_final.pth")
        checkpoint = next(
            (name for name in checkpoint_candidates if (fold_dir / name).is_file()),
            None,
        )
        if checkpoint is None:
            sys.exit(
                f"ERROR: No checkpoint_best.pth or checkpoint_final.pth found in {fold_dir}"
            )
    else:
        checkpoint = args.checkpoint
        if not (fold_dir / checkpoint).is_file():
            sys.exit(f"ERROR: Checkpoint not found: {fold_dir / checkpoint}")

    available = discover_input_cases(input_dir)
    if not available:
        sys.exit(
            "ERROR: No input channel files found. Expected filenames such as "
            "BraTSPED_00001_0000.nii.gz."
        )

    if args.subject:
        selected = [normalize_subject(args.subject)]
    elif args.subjects:
        selected = [normalize_subject(s) for s in args.subjects]
    else:
        selected = sorted(available)

    if len(selected) != len(set(selected)):
        sys.exit("ERROR: Duplicate subject IDs were supplied.")

    missing_cases = [case for case in selected if case not in available]
    if missing_cases:
        sys.exit(
            "ERROR: These requested subject(s) were not found in the input folder: "
            + ", ".join(missing_cases)
        )

    incomplete = {}
    for case in selected:
        missing_channels = [ch for ch in CHANNELS if ch not in available[case]]
        if missing_channels:
            incomplete[case] = missing_channels

    if incomplete:
        lines = [
            f"  {case}: missing " + ", ".join(channels)
            for case, channels in sorted(incomplete.items())
        ]
        sys.exit(
            "ERROR: Each selected subject must have all four modalities:\n"
            + "\n".join(lines)
        )

    if shutil.which("nnUNetv2_predict") is None:
        sys.exit(
            "ERROR: nnUNetv2_predict is not on PATH. Activate the environment "
            "where nnU-Net v2 is installed."
        )

    output_dir = (
        args.output.expanduser().resolve()
        if args.output
        else fold_dir / "predictions"
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    env = os.environ.copy()
    env["nnUNet_results"] = str(results_root)

    # nnUNetv2_predict accepts an input directory, not a list of case IDs.
    # Stage only the requested subjects using symlinks (copy if symlinks fail).
    with tempfile.TemporaryDirectory(prefix="nnunet_selected_cases_") as temp_name:
        staged_input = Path(temp_name)
        for case in selected:
            for channel in CHANNELS:
                source = available[case][channel]
                target = staged_input / source.name
                try:
                    target.symlink_to(source)
                except OSError:
                    shutil.copy2(source, target)

        command = [
            "nnUNetv2_predict",
            "-i", str(staged_input),
            "-o", str(output_dir),
            "-d", "Dataset202_BraTS",
            "-c", "3d_fullres",
            "-p", "nnUNetResEncUNetLPlans",
            "-tr", "nnUNetTrainer",
            "-f", "2",
            "-chk", checkpoint,
            "-device", args.device,
            "-npp", str(args.npp),
            "-nps", str(args.nps),
        ]
        if args.continue_prediction:
            command.append("--continue_prediction")

        print("\n========== nnU-Net prediction ==========")
        print(f"Input folder : {input_dir}")
        print(f"Selected cases ({len(selected)}): {', '.join(selected)}")
        print(f"Model folder : {fold_dir}")
        print(f"Checkpoint   : {checkpoint}")
        print(f"Device       : {args.device}")
        print(f"Output folder: {output_dir}")
        print("\nRunning:")
        print(" ".join(command))
        print("========================================\n")

        try:
            subprocess.run(command, env=env, check=True)
        except subprocess.CalledProcessError as exc:
            sys.exit(f"ERROR: nnU-Net prediction failed (exit code {exc.returncode}).")

    print("\nPrediction command completed.")
    print(f"Check output files in: {output_dir}")
    for case in selected:
        expected = output_dir / f"{case}.nii.gz"
        print(f"  {'FOUND' if expected.is_file() else 'CHECK'}  {expected.name}")


if __name__ == "__main__":
    main()
