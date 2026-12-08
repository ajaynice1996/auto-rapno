#!/usr/bin/env python3
"""
Central configuration for Dataset202_BraTS inference.

The two MedNeXt models use the legacy nnunet_mednext framework.
The remaining models use nnU-Net v2.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
DATASET_NAME = "Dataset202_BraTS"
INPUT_SUBFOLDER = "nnUNet_raw/Dataset202_BraTS/imagesTs"
OUTPUT_FOLDER_NAME = "predictions"

# nnU-Net v2 results are stored inside this repository.
NNUNET_RESULTS_ROOT = REPO_ROOT / "nnUNet_results" / DATASET_NAME

# MedNeXt is a sibling repository:
# ~/Documents/auto-rapno/nnUNet
# ~/Documents/auto-rapno/mednext
MEDNEXT_ROOT = (REPO_ROOT.parent / "mednext").resolve()
# Use the Python environment belonging to the MedNeXt repository, not nnUNet/.venv.
MEDNEXT_PYTHON = MEDNEXT_ROOT / ".venv" / "bin" / "python"
MEDNEXT_RESULTS_ROOT = MEDNEXT_ROOT / "nnUNet_results"
MEDNEXT_TASK_NAME = "Task202_BraTS"
MEDNEXT_CONFIGURATION = "3d_fullres"

# Ground-truth segmentation directory
GROUND_TRUTH_FOLDER = (
    REPO_ROOT / "nnUNet_raw" / DATASET_NAME / "labelsTr"
)

MODELS = [
    # {
    #     "key": "mednext_kernel3",
    #     "display_name": "MedNeXt S - kernel 3",
    #     "framework": "mednext",
    #     "model_dir": MEDNEXT_RESULTS_ROOT / "nnUNet" / MEDNEXT_CONFIGURATION /
    #                  MEDNEXT_TASK_NAME /
    #                  "nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1",
    #     "trainer": "nnUNetTrainerV2_MedNeXt_S_kernel3",
    #     "plans": "nnUNetPlansv2.1_trgSp_1x1x1",
    #     "task": MEDNEXT_TASK_NAME,
    #     "folds": (2,),
    #     # Legacy MedNeXt expects the checkpoint basename without ".model".
    #     "checkpoint": "model_best",
    #     "enabled": True,
    # },
    # {
    #     "key": "mednext_kernel5",
    #     "display_name": "MedNeXt S - kernel 5",
    #     "framework": "mednext",
    #     "model_dir": MEDNEXT_RESULTS_ROOT / "nnUNet" / MEDNEXT_CONFIGURATION /
    #                  MEDNEXT_TASK_NAME /
    #                  "nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1",
    #     "trainer": "nnUNetTrainerV2_MedNeXt_S_kernel5",
    #     "plans": "nnUNetPlansv2.1_trgSp_1x1x1",
    #     "task": MEDNEXT_TASK_NAME,
    #     "folds": (2,),
    #     "checkpoint": "model_best",
    #     "enabled": True,
    # },
    {
        "key": "nnunet_baseline",
        "display_name": "nnU-Net baseline",
        "framework": "nnunetv2",
        "model_dir": NNUNET_RESULTS_ROOT / "nnUNetTrainer__nnUNetPlans__3d_fullres",
        "folds": (2,),
        "checkpoint": "checkpoint_best.pth",
        "enabled": True,
    },
    {
        "key": "resencunet_l",
        "display_name": "ResEncUNet-L",
        "framework": "nnunetv2",
        "model_dir": NNUNET_RESULTS_ROOT / "nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres",
        "folds": (2,),
        "checkpoint": "checkpoint_best.pth",
        "enabled": True,
    },
    {
        "key": "primus_v2s",
        "display_name": "Primus V2S",
        "framework": "nnunetv2",
        "model_dir": NNUNET_RESULTS_ROOT / "nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres",
        "folds": (2,),
        "checkpoint": "checkpoint_best.pth",
        "enabled": True,
    },
    {
        "key": "primus_v3s",
        "display_name": "Primus V3S",
        "framework": "nnunetv2",
        "model_dir": NNUNET_RESULTS_ROOT / "nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres",
        "folds": (2,),
        "checkpoint": "checkpoint_best.pth",
        "enabled": True,
    },
]

# T1c-only ET models. These take one input channel: CASE_0001.nii.gz.
# Their predictions are binary: 0 = background, 1 = ET.
ET_MODELS = [
    {
        "key": "et_resencunet_l_500",
        "display_name": "ET-only ResEncUNet-L (500 epochs, T1c)",
        "framework": "nnunetv2",
        "modality": "t1c",
        "channel_suffix": "_0001",
        "output_classes": {0: "background", 1: "ET"},
        "model_dir": (
            REPO_ROOT
            / "nnUNet_results_ET"
            / "Dataset202_BraTS"
            / "nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres"
        ),
        "folds": (2,),
        "checkpoint": "checkpoint_best.pth",
        "enabled": True,
    },
]


# Reserved for a later ensemble workflow. This script runs independent models only.
ENSEMBLES = {}
