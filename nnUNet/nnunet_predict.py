# # nnUNet evaluation script for BraTSPED dataset
# # Evaluate per case for nnUNet predictions
# # Subject	ET_Dice	ET_IoU	TC_Dice	TC_IoU	WT_Dice	WT_IoU
# # BraTSPED_00001	0.75	0.61	0.69	0.54	0.80	0.67
# # BraTSPED_00002	0.00	0.00	0.61	0.45	0.78	0.62

import torch
import os

model_path = "nnUNet/nnUNet_results/Dataset2024/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/checkpoint_best.pth"

if os.path.exists(model_path):
    print("✅ Model checkpoint found:", model_path)

    # Explicitly allow full pickle loading
    checkpoint = torch.load(model_path, map_location="cpu", weights_only=False)

    print("Checkpoint keys:", checkpoint.keys())  # should have 'state_dict', 'epoch', etc.
else:
    print("❌ File not found:", model_path)

# Load model

import os
import torch

# Path to your nnU-Net model checkpoint
model_path = "nnUNet/nnUNet_results/Dataset2024/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/checkpoint_best.pth"

# 1. Check if the model exists
if os.path.exists(model_path):
    print("✅ Model checkpoint found:", model_path)

    # 2. Load the model weights
    checkpoint = torch.load(model_path, map_location=torch.device('cpu'))  # change to 'cuda' if GPU available
    print("Checkpoint keys:", checkpoint.keys())  # usually contains 'state_dict', 'epoch', etc.

    # If you want the nnU-Net network, you must first initialize the correct architecture
    from nnunetv2.training.nnUNetTrainer.nnUNetTrainer import nnUNetTrainer
    from nnunetv2.paths import nnUNet_preprocessed, nnUNet_results

    # Initialize trainer with same settings used for training
    trainer = nnUNetTrainer(
        plans_file_or_dict=None,
        fold=2,
        dataset_json=None,
        unpack_dataset=False
    )

    trainer.initialize_network()  # builds model architecture
    trainer.load_checkpoint(model_path, train=False)  # loads weights into the model

    model = trainer.network
    model.eval()

    print("✅ Model successfully loaded and ready for inference.")

else:
    print("❌ Model checkpoint not found at:", model_path)

# import os
# import numpy as np
# import nibabel as nib
# import pandas as pd
# from sklearn.metrics import jaccard_score


# # Set paths
# pred_dir = "../nnUNet/nnUNet_results/Dataset2024/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation"
# gt_dir = "../nnUNet/nnUNet_preprocessed/Dataset2024/gt_segmentations"

# # Region label logic
# def extract_regions(seg):
#     # print(np.unique(seg))
#     regions = {}
#     regions["ET"] = (seg == 1)          # Enhancing Tumor
#     regions["TC"] = np.isin(seg, [1,2,3])  # Tumor Core (ET + Necrosis)
#     regions["WT"] = seg > 0            # Whole Tumor
#     return regions

# # Dice and IoU
# def compute_metrics(pred, gt):
#     intersection = np.logical_and(pred, gt).sum()
#     union = np.logical_or(pred, gt).sum()
#     dice = (2.0 * intersection) / (pred.sum() + gt.sum() + 1e-8)
#     iou = intersection / (union + 1e-8)
#     return round(dice, 4), round(iou, 4)

# # Compare all matching cases
# results = []
# for fname in sorted(os.listdir(pred_dir)):
#     if not fname.endswith(".nii.gz"):
#         continue
#     case_id = fname.replace(".nii.gz", "")
#     pred_path = os.path.join(pred_dir, fname)
#     gt_path = os.path.join(gt_dir, fname)
    
#     if not os.path.exists(gt_path):
#         print(f"Missing GT: {gt_path}")
#         continue

#     pred = nib.load(pred_path).get_fdata().astype(np.uint8)
#     gt = nib.load(gt_path).get_fdata().astype(np.uint8)

#     pred_regions = extract_regions(pred)
#     gt_regions = extract_regions(gt)

#     row = {"Subject": case_id}
#     for region in ["ET", "TC", "WT"]:
#         dice, iou = compute_metrics(pred_regions[region], gt_regions[region])
#         row[f"{region}_Dice"] = dice
#         row[f"{region}_IoU"] = iou
#     results.append(row)

# # Save as CSV
# df = pd.DataFrame(results)
# df.to_csv("nnunet_eval_per_case.csv", index=False)
# print(df.head())

# # Display Statistics

# import os
# import nibabel as nib
# import numpy as np
# import matplotlib.pyplot as plt

# # Paths
# pred_dir = "../nnUNet/nnUNet_results/Dataset2024/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation"
# gt_dir = "../nnUNet/nnUNet_preprocessed/Dataset2024/gt_segmentations"
# out_dir = "nnunet_seg_vis"
# os.makedirs(out_dir, exist_ok=True)

# # Choose axis: 0 = sagittal, 1 = coronal, 2 = axial
# slice_axis = 2

# def overlay_diff(gt, pred, slice_idx):
#     # Binary mask of each
#     gt_mask = gt > 0
#     pred_mask = pred > 0

#     # Overlay codes
#     tp = np.logical_and(gt_mask, pred_mask)      # Green
#     fp = np.logical_and(pred_mask, ~gt_mask)     # Red
#     fn = np.logical_and(gt_mask, ~pred_mask)     # Blue

#     # Initialize blank RGB image
#     overlay = np.zeros(gt.shape + (3,), dtype=np.uint8)
#     overlay[tp] = [0, 255, 0]     # Green = TP
#     overlay[fp] = [255, 0, 0]     # Red = FP
#     overlay[fn] = [0, 0, 255]     # Blue = FN

#     if slice_axis == 0:
#         return overlay[slice_idx, :, :]
#     elif slice_axis == 1:
#         return overlay[:, slice_idx, :]
#     else:
#         return overlay[:, :, slice_idx]

# # Visualize
# for fname in sorted(os.listdir(pred_dir)):
#     if not fname.endswith(".nii.gz"):
#         continue

#     pred_path = os.path.join(pred_dir, fname)
#     gt_path = os.path.join(gt_dir, fname)
#     if not os.path.exists(gt_path):
#         continue

#     pred = nib.load(pred_path).get_fdata().astype(np.uint8)
#     gt = nib.load(gt_path).get_fdata().astype(np.uint8)

#     # Choose central slice
#     slice_idx = pred.shape[slice_axis] // 2
#     overlay = overlay_diff(gt, pred, slice_idx)

#     plt.figure(figsize=(6, 6))
#     plt.imshow(overlay)
#     plt.title(f"{fname} (slice {slice_idx})")
#     plt.axis("off")
#     plt.tight_layout()
#     plt.savefig(os.path.join(out_dir, f"{fname.replace('.nii.gz', '')}_slice{slice_idx}.png"))
#     plt.close()

# print(f"Saved overlays to: {out_dir}")


import os
import numpy as np
import nibabel as nib
from medpy.metric import binary
from glob import glob

# Paths
pred_dir = "../nnUNet/nnUNet_results/Dataset2024/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation/"
gt_dir = "../nnUNet/nnUNet_preprocessed/Dataset2024/gt_segmentations"

# Output metrics
dice_scores = {}
iou_scores = {}

# Helper: Dice and IoU per class
def compute_metrics(pred, gt, label_id):
    pred_bin = (pred == label_id).astype(np.uint8)
    gt_bin = (gt == label_id).astype(np.uint8)

    if np.sum(pred_bin) == 0 and np.sum(gt_bin) == 0:
        return 1.0, 1.0  # Perfect match (both empty)

    try:
        dice = binary.dc(pred_bin, gt_bin)
        iou = binary.jc(pred_bin, gt_bin)
    except:
        dice, iou = 0.0, 0.0

    return dice, iou

# Get list of predicted files
pred_files = sorted(glob(os.path.join(pred_dir, "*.nii.gz")))
print(f"Found {len(pred_files)} predicted files.")

# Loop through all predicted files
for pred_path in pred_files:
    base = os.path.basename(pred_path)
    subject_id = base.replace(".nii.gz", "")
    print(f"Processing {subject_id}...")
    gt_path = os.path.join(gt_dir, base)
    if not os.path.exists(gt_path):
        print(f"Missing GT for {subject_id}")
        continue

    pred = nib.load(pred_path).get_fdata().astype(np.uint8)
    gt = nib.load(gt_path).get_fdata().astype(np.uint8)

    # Compute metrics per class (1–3)
    scores = {}
    for label in [1, 2, 3, 4]:  # adjust for your dataset
        dice, iou = compute_metrics(pred, gt, label)
        scores[f"label_{label}"] = {"Dice": dice, "IoU": iou}

    dice_scores[subject_id] = {k: v["Dice"] for k, v in scores.items()}
    iou_scores[subject_id] = {k: v["IoU"] for k, v in scores.items()}

# Show sample
import pandas as pd

df_dice = pd.DataFrame.from_dict(dice_scores, orient="index")
df_iou = pd.DataFrame.from_dict(iou_scores, orient="index")

print("Mean Dice per class:")
print(df_dice.mean())

print("\nMean IoU per class:")
print(df_iou.mean())

# # Optional: Save to CSV
# df_dice.to_csv("dice_scores.csv")
# df_iou.to_csv("iou_scores.csv")

# for all statistics
# Subject

# Label1_Dice, Label1_IoU → for ET

# Label2_Dice, Label2_IoU → for Necrosis

# Label3_Dice, Label3_IoU → for Edema

# TC_Dice, TC_IoU → all tumor classes (core)

# WT_Dice, WT_IoU → whole tumor (any label > 0)

import os
import numpy as np
import nibabel as nib
import pandas as pd

# === CONFIG ===
model_name = "nnUNetTrainer__nnUNetPlans__3d_fullres"
pred_dir = "../nnUNet/nnUNet_results/Dataset2024/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation"
gt_dir = "../nnUNet/nnUNet_preprocessed/Dataset2024/gt_segmentations"

# === METRIC FUNCTION ===
def compute_metrics(pred, gt):
    intersection = np.logical_and(pred, gt).sum()
    union = np.logical_or(pred, gt).sum()
    dice = (2.0 * intersection) / (pred.sum() + gt.sum() + 1e-8)
    iou = intersection / (union + 1e-8)
    return round(dice, 4), round(iou, 4)

# === EVALUATE EACH SUBJECT ===
results = []
for fname in sorted(os.listdir(pred_dir)):
    if not fname.endswith(".nii.gz"):
        continue

    case_id = fname.replace(".nii.gz", "")
    pred_path = os.path.join(pred_dir, fname)
    gt_path = os.path.join(gt_dir, fname)

    if not os.path.exists(gt_path):
        print(f"Missing GT: {gt_path}")
        continue

    pred = nib.load(pred_path).get_fdata().astype(np.uint8)
    gt = nib.load(gt_path).get_fdata().astype(np.uint8)

    row = {"Subject": case_id}

    for label in [1, 2, 3, 4]:
        pred_mask = (pred == label)
        gt_mask = (gt == label)
        dice, _ = compute_metrics(pred_mask, gt_mask)
        row[f"Label{label}_Dice"] = dice

    # Composite Regions
    tc_pred = np.isin(pred, [1, 2, 3])  # Tumor Core
    tc_gt = np.isin(gt, [1, 2, 3, 4])
    dice_tc, _ = compute_metrics(tc_pred, tc_gt)
    row["TC_Dice"] = dice_tc

    wt_pred = pred > 0
    wt_gt = gt > 0
    dice_wt, _ = compute_metrics(wt_pred, wt_gt)
    row["WT_Dice"] = dice_wt

    results.append(row)

# === SAVE SUBJECT-WISE RESULTS ===
df = pd.DataFrame(results)
df.to_csv("nnunet_eval_labels_and_regions.csv", index=False)
print("\n✅ Subject-wise Dice scores saved as 'nnunet_eval_labels_and_regions.csv'")
print(df.head())

# === COMPUTE & DISPLAY MEAN DICE SCORES ===
mean_dice_row = df[[col for col in df.columns if col.endswith("_Dice")]].mean().round(4)
mean_dice_df = pd.DataFrame([mean_dice_row])
mean_dice_df.insert(0, "Model", model_name)

print("\n✅ Mean Dice Scores (per label and region):")
print(mean_dice_df.to_string(index=False))

# === SAVE MEAN SUMMARY ===
mean_dice_df.to_csv("nnunet_mean_dice_per_label.csv", index=False)
