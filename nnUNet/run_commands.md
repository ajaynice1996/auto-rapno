# Single-subject run commands

Copy and paste these commands one block at a time.

This example uses `BraTSPED_00005`. Replace that ID in every command to run
another case. Prediction reads `nnUNet_raw/Dataset202_BraTS/imagesTs/`.
SynthSeg and reporting currently read `nnUNet_raw/Dataset202_BraTS/imagesTr/`.

Activate the environment first:

```bash
cd /home/ashar/Documents/auto-rapno/nnUNet
source .venv/bin/activate
cd nnunet_autorapno
```

## Independent commands

Run these in order for one subject.

### 1. All four-sequence models

This runs the nnU-Net v2 models and both MedNeXt models. Stay in `nnUNet/.venv`.
Predictions are saved in `nnUNet_results/Dataset202_BraTS/<model>/fold_2/predictions`.

```bash
python 01_predict_all.py --subject BraTSPED_00005 --dry-run
```

```bash
python 01_predict_all.py --subject BraTSPED_00005
```

```bash
python 01_predict_all.py --subjects BraTSPED_00003 BraTSPED_00010
```

### 1a. nnU-Net v2 models only

```bash
python 01_predict_multimodels.py --subject BraTSPED_00005 --dry-run
```

```bash
python 01_predict_multimodels.py --subject BraTSPED_00005 --device cuda
```

### 1b. MedNeXt models only

```bash
python 01_predict_mednext.py --subject BraTSPED_00005 --dry-run
```

```bash
python 01_predict_mednext.py --subject BraTSPED_00005
```

```bash
python 01_predict_mednext.py --subjects BraTSPED_00003 BraTSPED_00010
```

### 2. ET-only prediction

```bash
python 02_predict_et_model.py --subject BraTSPED_00005 --dry-run
```

```bash
python 02_predict_et_model.py --subject BraTSPED_00005 --device cuda
```

### 3. Combine predictions

```bash
python 03_compute_ensemble.py --subject BraTSPED_00005 --dry-run
```

```bash
python 03_compute_ensemble.py --subject BraTSPED_00005 --et-rule union --net-rule union --cc-rule majority --ed-rule union
```

Default sources: ET uses only `et_resencunet_l_500`. NET, CC, and ED use the
four multimodal models.

### 4. Brain parcellation

```bash
python 05_run_synthseg.py --subject BraTSPED_00005
```

### 5. Validate alignment

```bash
python 05_validate_synthseg.py --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

### 6. Tumor-anatomy overlap

```bash
python 07_tumor_anatomical_overlap.py --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

### 7. Combined visualization

```bash
python 08_combined_tumor_anatomy_visualization.py --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

### 8. Prepare MRI and segmentation images

```bash
python 09_prepare_mri_and_segmentation_inputs.py --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

### 9. Prepare structured case data

```bash
python 10_prepare_case_data.py --subject BraTSPED_00005
```

### 10. Generate the Gemini report

Default image mode is `auto`: start with the 10-image fast set, correct
checker warnings, and fall back to the full 35-37 image set only if needed.

Check inputs without calling Gemini:

```bash
python 11_generate_gemini_report.py --subject BraTSPED_00005 --dry-run
```

```bash
python 11_generate_gemini_report.py --subject BraTSPED_00005 --dry-run --image-set fast
```

Auto mode, the default:

```bash
python 11_generate_gemini_report.py --subject BraTSPED_00005 --stage all --image-set auto
```

Fast mode only, about 9-10 high-yield images:

```bash
python 11_generate_gemini_report.py --subject BraTSPED_00005 --stage all --image-set fast
```

Full 35-37 image set:

```bash
python 11_generate_gemini_report.py --subject BraTSPED_00005 --stage all --image-set full
```

Run the two Gemini stages separately in fast mode:

```bash
python 11_generate_gemini_report.py --subject BraTSPED_00005 --stage images --image-set fast
```

```bash
python 11_generate_gemini_report.py --subject BraTSPED_00005 --stage report
```

The named report is written to:

```text
nnUNet/brain_tumor_reporting/reporting/gemini/BraTSPED_00005/generated/BraTSPED_00005.md
```

## Complete pipeline

`run_reporting_pipeline.sh` does not run prediction. Run steps 1-3 first if
the ensemble mask is not already in
`nnUNet_results/Dataset202_BraTS/class_ensembles/`.

Then run the remaining stages for one subject from the repository root.
Default Gemini mode is `auto`.

```bash
cd /home/ashar/Documents/auto-rapno
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles --gemini-image-set auto
```

The same command from `nnUNet/` after activating the environment:

```bash
cd /home/ashar/Documents/auto-rapno/nnUNet
source .venv/bin/activate
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles --gemini-image-set auto
```

Fast mode, about 9-10 high-yield images:

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles --gemini-image-set fast
```

Full 35-37 image set:

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles --gemini-image-set full
```

Dry-run Gemini after the preparation stages:

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles --gemini-image-set fast --gemini-dry-run
```

Inputs already prepared: generate or regenerate the report only:

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --gemini-only --gemini-image-set auto --gemini-force
```

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --gemini-only --gemini-image-set fast --gemini-force
```

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --gemini-only --gemini-image-set full --gemini-force
```

Rebuild the named selected report from an existing synthesized report:

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --subject BraTSPED_00005 --gemini-stage select
```

```bash
./nnunet_autorapno/run_reporting_pipeline.sh --help
```

