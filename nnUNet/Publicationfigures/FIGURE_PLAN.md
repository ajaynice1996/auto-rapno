# Publication figures

These figures are the manuscript set.

1. `Figure1_workflow.png` — pictorial workflow for BraTSPED_00029: four MRI modalities, four-class models, ET-only model, class ensemble, SynthSeg parcellation, JSON case construction, and the named report excerpt.
2. `Figure2_model_comparison.png` — two report-subject rows. The first column is the original T1c image. Remaining columns are the four four-class models and the class ensemble.
3. `Figure3_et_comparison.png` — three report-subject rows. The first column is the original T1c image. Remaining columns are the four four-class models and the ET-only model.
4. Per-subject check figures are in `subjects/Figure2/` and `subjects/Figure3/`, named with the subject ID and figure name. These are generated for the first 15 validation subjects in `VAL.TXT`. In those subject figures, column 1 is the original T1c image and column 2 is the ground-truth overlay.

Figure 4 is not regenerated here. The anatomy figures already exist in `brain_tumor_reporting/outputs/visualization`.

DSC values are computed against `labelsTr` for the 52 validation subjects in `VAL.TXT`. Both-empty classes receive DSC 1.0.

BraTSPED_00002 has a named report but no fold-2 model predictions, so subject-level model-comparison figures are generated for the other eight report subjects.
