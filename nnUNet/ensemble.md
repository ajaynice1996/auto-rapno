# Ensemble rule selection

This note records the selected class-ensemble combination. Segmentation masks for the selected rule are written in `nnUNet_results/Dataset202_BraTS/best_class_ensemble`.

DSC is the mean on the 52 validation subjects in `brain_tumor_reporting/VAL.TXT`, scored against `nnUNet_raw/Dataset202_BraTS/labelsTr`. Both-empty classes receive DSC 1.0. Combined maps use label priority ED < CC < NET < ET.

## Selected combination

Use majority vote within each class. Majority means at least `(n // 2) + 1` source models predict that class: 2 of 3, or 3 of 4.

| Class | Sources | Rule |
| --- | --- | --- |
| ET | PrimusV3S + MedNeXt_k5_pp + ET500_ResEncL | majority |
| NET | ResEncL + PrimusV3S + MedNeXt_k3_pp | majority |
| CC | nnUNet + ResEncL + MedNeXt_k3_pp | majority |
| ED | nnUNet + ResEncL + MedNeXt_k3_pp + MedNeXt_k5_raw | majority |

Assembled validation DSC for this selected map:

| Ensemble | ET | NET | CC | ED | TC | WT | Mean ET/NET/CC/ED |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Selected majority ensemble | 0.675 | 0.751 | 0.645 | 0.678 | 0.873 | 0.895 | 0.687 |
| Current class ensemble | 0.664 | 0.743 | 0.606 | 0.575 | 0.862 | 0.889 | 0.647 |

The selected rule improves mean four-class DSC from 0.647 to 0.687. The largest gain is edema, where the current four-model union is 0.575.

Written output directory:

`nnUNet/nnUNet_results/Dataset202_BraTS/best_class_ensemble`

The current reporting masks remain in `nnUNet/nnUNet_results/Dataset202_BraTS/class_ensembles` until the reporting pipeline is switched to the selected combination.

## Recommended model sources

These are the recommended models from `nnUNet_results/COMPLETE_PEDBRATSSAM_MODEL`.

| Model | Folder |
| --- | --- |
| nnUNet | `nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/validation` |
| ResEncL | `nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation` |
| PrimusV2S | `nnUNet_results/Dataset202_BraTS/nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres/fold_2/validation` |
| PrimusV3S | `nnUNet_results/Dataset202_BraTS/nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres/fold_2/validation` |
| MedNeXt_k3_raw | `nnUNet_results/Dataset202_BraTS/nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw` |
| MedNeXt_k3_pp | `nnUNet_results/Dataset202_BraTS/nnUNetTrainerV2_MedNeXt_S_kernel3__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed` |
| MedNeXt_k5_raw | `nnUNet_results/Dataset202_BraTS/nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw` |
| MedNeXt_k5_pp | `nnUNet_results/Dataset202_BraTS/nnUNetTrainerV2_MedNeXt_S_kernel5__nnUNetPlansv2.1_trgSp_1x1x1/fold_2/validation_raw_postprocessed` |
| ET500_ResEncL | `nnUNet_results_ET/Dataset202_BraTS/nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/fold_2/validation` |

ET may use all-class models plus ET-only models. NET, CC, and ED use all-class models only.

## Individual recommended models

| Model | ET | NET | CC | ED | TC | WT | Mean ET/NET/CC/ED |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MedNeXt_k5_pp | 0.654 | 0.737 | 0.611 | 0.682 | 0.865 | 0.898 | 0.671 |
| ResEncL | 0.656 | 0.736 | 0.652 | 0.639 | 0.867 | 0.890 | 0.671 |
| MedNeXt_k5_raw | 0.654 | 0.734 | 0.611 | 0.682 | 0.864 | 0.898 | 0.670 |
| MedNeXt_k3_pp | 0.612 | 0.747 | 0.613 | 0.667 | 0.876 | 0.905 | 0.660 |
| MedNeXt_k3_raw | 0.612 | 0.747 | 0.613 | 0.666 | 0.874 | 0.903 | 0.659 |
| PrimusV3S | 0.625 | 0.740 | 0.569 | 0.672 | 0.867 | 0.892 | 0.651 |
| PrimusV2S | 0.634 | 0.721 | 0.611 | 0.634 | 0.856 | 0.889 | 0.650 |
| nnUNet | 0.592 | 0.742 | 0.543 | 0.642 | 0.875 | 0.901 | 0.630 |
| ET500_ResEncL | 0.664 | — | — | — | — | — | — |

No single all-class model beats the selected majority ensemble on mean four-class DSC.

## Other assembled rules

| Rule | ET | NET | CC | ED | TC | WT | Mean ET/NET/CC/ED |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Previous adaptive_ui sources, oracle | 0.738 | 0.770 | 0.680 | 0.685 | 0.894 | 0.910 | 0.718 |
| Selected majority ensemble | 0.675 | 0.751 | 0.645 | 0.678 | 0.873 | 0.895 | 0.687 |
| Best deployable class rule, including at-least-2 | 0.675 | 0.757 | 0.647 | 0.668 | 0.874 | 0.901 | 0.687 |
| Best single model per class | 0.664 | 0.743 | 0.643 | 0.677 | 0.864 | 0.896 | 0.682 |
| Previous recommended sources, majority | 0.656 | 0.741 | 0.635 | 0.679 | 0.863 | 0.891 | 0.678 |
| Best intersection per class | 0.643 | 0.725 | 0.624 | 0.676 | 0.817 | 0.841 | 0.667 |
| Best union per class | 0.631 | 0.742 | 0.597 | 0.623 | 0.881 | 0.906 | 0.648 |
| Current class ensemble | 0.664 | 0.743 | 0.606 | 0.575 | 0.862 | 0.889 | 0.647 |

`adaptive_ui` chooses union or intersection from ground-truth Dice on each case. It is an oracle upper bound, not a deployable inference rule. The selected production rule is the majority ensemble above.

Best deployable class-wise DSC before assembly:

| Class | Best deployable candidate | DSC |
| --- | --- | --- |
| ET | PrimusV3S + MedNeXt_k5_pp + ET500_ResEncL, majority | 0.675 |
| NET | ResEncL + PrimusV3S + MedNeXt_k3_raw + MedNeXt_k3_pp, at least 2 | 0.757 |
| CC | ResEncL only | 0.652 |
| ED | PrimusV3S + MedNeXt_k3_pp + MedNeXt_k5_raw + MedNeXt_k5_pp, at least 2 | 0.687 |

After the four class masks are written into one label map, the majority combination has the higher mean four-class DSC, so that is the selected rule.

## Computed outputs

The selected majority combination was computed for the 52 validation subjects with `nnunet_autorapno/17_compute_best_class_ensemble.py`. Written files:

- `nnUNet_results/Dataset202_BraTS/best_class_ensemble/{subject}.nii.gz`
- class masks under `best_class_ensemble/details/{subject}/`
- `best_class_ensemble/ensemble_summary.json`
- `best_class_ensemble/ensemble_summary.csv`

Rescoring the written maps reproduced the selected assembled DSC: ET 0.675, NET 0.751, CC 0.645, ED 0.678, TC 0.873, WT 0.895, mean four-class 0.687.
