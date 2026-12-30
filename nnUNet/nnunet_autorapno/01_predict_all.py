#!/usr/bin/env python3
"""Run every configured four-sequence model for the selected subjects.

Uses nnUNet/.venv. nnU-Net v2 models run in this environment. MedNeXt models
are started internally with nnUNet/mednext/.venv.

Predictions are saved in:
    nnUNet_results/Dataset202_BraTS/<model>/fold_2/predictions/

Examples:
    python 01_predict_all.py --subject BraTSPED_00005
    python 01_predict_all.py --subjects BraTSPED_00003 BraTSPED_00010
    python 01_predict_all.py --all
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run nnU-Net v2 and MedNeXt models for one subject or several subjects."
    )
    parser.add_argument("--input", type=Path, default=None)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--subject")
    selection.add_argument("--subjects", nargs="+")
    selection.add_argument("--all", action="store_true")
    parser.add_argument("--device", choices=("cuda", "cpu", "mps"), default="cuda")
    parser.add_argument("--disable-tta", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--no-overlay", action="store_true")
    return parser.parse_args()


def subject_args(args: argparse.Namespace) -> list[str]:
    if args.subject:
        return ["--subject", args.subject]
    if args.subjects:
        return ["--subjects", *args.subjects]
    return ["--all"]


def run_command(command: list[str]) -> None:
    print("Running:", " ".join(command))
    subprocess.run(command, check=True)


def main() -> None:
    args = parse_args()
    python = sys.executable
    shared = subject_args(args)
    if args.input is not None:
        shared.extend(["--input", str(args.input)])
    if args.disable_tta:
        shared.append("--disable-tta")
    if args.dry_run:
        shared.append("--dry-run")
    if args.validate:
        shared.append("--validate")

    nnunet_command = [
        python,
        str(SCRIPT_DIR / "01_predict_multimodels.py"),
        *shared,
        "--device",
        args.device,
    ]
    if args.no_overlay:
        nnunet_command.append("--no-overlay")

    mednext_command = [
        python,
        str(SCRIPT_DIR / "01_predict_mednext.py"),
        *shared,
    ]

    run_command(nnunet_command)
    run_command(mednext_command)


if __name__ == "__main__":
    main()
