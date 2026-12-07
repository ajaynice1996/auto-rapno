
"""
Central configuration for Dataset202_BraTS model inference.

Repository structure:
    auto-rapno/
        nnUNet/
        mednext/

MedNeXt models use the separate legacy nnU-Net implementation.
The other models use the nnU-Net v2 inference implementation.

This configuration generates independent predictions.
ENSEMBLES is reserved for future ensemble experiments.
"""

from pathlib import Path

# ---------------------------------------------------------
# PROJECT PATHS
# ---------------------------------------------------------

# This config.py is located in the nnUNet repository root.
REPO_ROOT = Path(__file__).resolve().parent

DATASET_NAME = "Dataset202_BraTS"

INPUT_SUBFOLDER = "nnUNet_raw/Dataset202_BraTS/imagesTs"

OUTPUT_FOLDER_NAME = "predictions"

# Separate MedNeXt repository, located beside the nnUNet repository.
MEDNEXT_ROOT = (REPO_ROOT.parent / "mednext").resolve()

# MedNeXt trained model results.
MEDNEXT_RESULTS_ROOT = (
    MEDNEXT_ROOT
    / "nnUNet_results"
    / "nnUNet"
    / "3d_fullres"
    / "Task202_BraTS"
)

# Standard nnU-Net v2 model results.
NNUNET_RESULTS_ROOT = (
    REPO_ROOT
    / "nnUNet_results"
    / DATASET_NAME
)


# ---------------------------------------------------------
# MODEL CONFIGURATION
# ---------------------------------------------------------

MODELS = [

    # =====================================================
    # MEDNEXT MODELS
    # =====================================================

    {
        "key": "mednext_kernel3",
        "display_name": "MedNeXt S - kernel 3",

        "framework": "mednext",

        "model_dir": str(
            MEDNEXT_RESULTS_ROOT
            / "nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1"
        ),

        "folds": (2,),

        # Legacy MedNeXt checkpoint naming.
        # Verify that model_best.model exists in fold_2.
        "checkpoint": "model_best",

        "enabled": True,
    },

    {
        "key": "mednext_kernel5",
        "display_name": "MedNeXt S - kernel 5",

        "framework": "mednext",

        "model_dir": str(
            MEDNEXT_RESULTS_ROOT
            / "nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1"
        ),

        "folds": (2,),

        "checkpoint": "model_best",

        "enabled": True,
    },


    # =====================================================
    # STANDARD nnU-Net v2 MODELS
    # =====================================================

    {
        "key": "nnunet_baseline",
        "display_name": "nnU-Net baseline",

        "framework": "nnunetv2",

        "model_dir": str(
            NNUNET_RESULTS_ROOT
            / "nnUNetTrainer__nnUNetPlans__3d_fullres"
        ),

        "folds": (2,),

        "checkpoint": "checkpoint_best.pth",

        "enabled": True,
    },

    {
        "key": "resencunet_l",
        "display_name": "ResEncUNet-L",

        "framework": "nnunetv2",

        "model_dir": str(
            NNUNET_RESULTS_ROOT
            / "nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres"
        ),

        "folds": (2,),

        "checkpoint": "checkpoint_best.pth",

        "enabled": True,
    },

    {
        "key": "primus_v2s",
        "display_name": "Primus V2S",

        "framework": "nnunetv2",

        "model_dir": str(
            NNUNET_RESULTS_ROOT
            / "nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres"
        ),

        "folds": (2,),

        "checkpoint": "checkpoint_best.pth",

        "enabled": True,
    },

    {
        "key": "primus_v3s",
        "display_name": "Primus V3S",

        "framework": "nnunetv2",

        "model_dir": str(
            NNUNET_RESULTS_ROOT
            / "nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres"
        ),

        "folds": (2,),

        "checkpoint": "checkpoint_best.pth",

        "enabled": True,
    },
]


# ---------------------------------------------------------
# FUTURE ENSEMBLE CONFIGURATION
# ---------------------------------------------------------

# Not executed by the current independent prediction workflow.
# We will define class-specific ensemble strategies later.

ENSEMBLES = {

    # Example:
    #
    # "ensemble_et": {
    #     "display_name": "ET ensemble",
    #     "models": [
    #         "resencunet_l",
    #         "primus_v2s",
    #     ],
    #     "classes": [1],
    #     "method": "union",
    # },
}
