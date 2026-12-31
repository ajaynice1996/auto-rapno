# Publication figures

These figures are the manuscript set.

1. `Figure1_workflow.png` — pictorial workflow for BraTSPED_00029: four MRI modalities, four-class models, ET-only model, class ensemble, SynthSeg parcellation, JSON case construction, and the named report excerpt.
2. `Figure2_model_comparison.png` — two report-subject rows. The first column is the original T1c image. Remaining columns are nnU-Net, ResEncUNet-L, Primus V3S, MedNeXt k3 pp, MedNeXt k5 pp, and the selected majority class ensemble.
3. `Figure3_et_comparison.png` — three report-subject rows. The first column is the original T1c image. Remaining columns are Primus V3S, MedNeXt k5 pp, the ET-only model, and ET union.
4. Per-subject check figures are in `subjects/Figure2/` and `subjects/Figure3/`, named with the subject ID and figure name. These are generated for the first 15 validation subjects in `VAL.TXT`. In those subject figures, column 1 is the original T1c image and column 2 is the ground-truth overlay. Figure 2 then shows the selected-ensemble source models, including MedNeXt k3 pp and MedNeXt k5 pp, and the class ensemble. The higher mean four-class DSC panel is marked `higher`. Figure 3 then shows the ET sources and ET union. The higher ET DSC panel is marked `higher`. Better-result figures are in `subjects/Figure2_better/` and `subjects/Figure3_better/`. The pick table is `subjects/better.md`.

Figure 4 is not regenerated here. The anatomy figures already exist in `brain_tumor_reporting/outputs/visualization`.

The 41-case generated-versus-radiology comparison is saved as `generated_vs_radiology_comparison.md`, `generated_vs_radiology_comparison.csv`, and `generated_vs_radiology_comparison.png`. Radiology reports were used only as evaluation keys.

The through-00083 versus after-00083 accuracy split is saved as `generated_vs_radiology_after_00083.md`, `generated_vs_radiology_after_00083.csv`, and `generated_vs_radiology_after_00083.png`.

DSC values are computed against `labelsTr` for the 52 validation subjects in `VAL.TXT`. Both-empty classes receive DSC 1.0. Class-ensemble scores and overlays use `nnUNet_results/Dataset202_BraTS/best_class_ensemble`.

BraTSPED_00002 has a named report but no fold-2 model predictions, so it is not included in the subject check figures.

After updating predictions or the ensemble rule, recompute DSC and regenerate the subject check figures with:

```bash
python nnunet_autorapno/15_make_publication_figures.py --recompute-scores --subject-figures
```
