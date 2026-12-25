# auto-rapno

![BraTSPED_00005 tumor segmentation and anatomical overlap](asserts/BraTSPED_00005_combined_tumor_anatomy.png)

Agentic AI implementation of RAPNO-directed reporting: tumor segmentation,
brain parcellation, anatomical overlap, and Gemini-assisted reporting.

## Overview

Run the numbered scripts in order for the same subject. This guide uses
`BraTSPED_00005`; replace it throughout with your case ID. The case preparation
script discovers IDs in the `BraTSPED_<digits>` format. `nnUNet/` is the only working directory to execute this projetct.

- You need co-registered NIfTI MRI images, compatible trained tumor models.
- Gemini requires an API key.

## 1. Set up the environment

From the repository root:
```bash
cd nnUNet
python3 -m venv .venv
source .venv/bin/activate
# Install the appropriate PyTorch build for your hardware first:
# https://pytorch.org/get-started/locally/
python -m pip install -e .
python -m pip install google-genai python-dotenv

```

Use Python 3.10 or newer. Reactivate the environment and set the variables in
each new shell. CUDA is recommended for inference; use `--device cpu` in the
prediction commands if CUDA is unavailable. See the
[nnU-Net path setup](nnUNet/documentation/setting_up_paths.md).

## 2. Place the MRI data

Use four co-registered sequences with these filenames:

```text
nnUNet/nnUNet_raw/Dataset202_BraTS/
  imagesTs/                          # prediction inputs
    BraTSPED_00005_0000.nii.gz       # T1n
    BraTSPED_00005_0001.nii.gz       # T1c
    BraTSPED_00005_0002.nii.gz       # T2f / FLAIR
    BraTSPED_00005_0003.nii.gz       # T2w

  labelsTs/                          # optional reference masks
    BraTSPED_00005.nii.gz
```

keep them in `imagesTs/` and add `--input nnUNet_raw/Dataset202_BraTS/imagesTs` to **each** of scripts.

Predictions must use 0 for background, 1 for ET, 2 for NET, 3 for CC, and 4
for ED. The commands below pass the ensemble output to reporting with
`--seg-dir`; without that option, the reporting scripts can use `labelsTs/`.

## 3. Place the tumor models

Edit [`nnUNet/config.py`](nnUNet/config.py) to match your trained models.
The current enabled entries expect:

```text
nnUNet/nnUNet_results/Dataset202_BraTS/
  nnUNetTrainer__nnUNetPlans__3d_fullres/                 # nnunet_baseline
  nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/      # resencunet_l
  nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres/      # primus_v2s
  nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres/      # primus_v3s

nnUNet/nnUNet_results_ET/Dataset202_BraTS/
  nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/
                                                           # et_resencunet_l_500
```

Each configured folder needs `dataset.json`, `plans.json`, and
`fold_2/checkpoint_best.pth` for the current configuration. Keep any other
files required by the trained model. The first four models use all sequences;

The ET-only model uses T1c; labels _00001. Update `model_dir`, `folds`, `checkpoint`, and `enabled` in `MODELS` or `ET_MODELS` if your setup differs. Select individual enabled models using `--model <key>`.

## 4. Brain parcellation

The SynthSeg source is in
[`nnUNet/external/SynthSeg/`](nnUNet/external/SynthSeg/). The wrapper expects
its own Python executable at
`nnUNet/external/SynthSeg/.venv_synthseg/bin/python`. With Python 3.8 installed, run from `nnUNet/`:

```bash
python3.8 -m venv external/SynthSeg/.venv_synthseg
external/SynthSeg/.venv_synthseg/bin/python -m pip install \
  -r external/SynthSeg/requirements_python3.8.txt
```

See the [upstream SynthSeg installation guide](https://github.com/BBillot/SynthSeg#installation)
for supported environments. The wrapper forces SynthSeg onto the CPU.

Download the missing weights from the
[official SynthSeg model download](https://liveuclac-my.sharepoint.com/:f:/g/personal/rmappmb_ucl_ac_uk/EtlNnulBSUtAvOP6S99KcAIBYzze7jTPsmFk2_iHqKDjEw?e=rBP0RO)
and place them directly in `nnUNet/external/SynthSeg/models/`:

```text
models/
  synthseg_robust_2.0.h5  # default robust model
  synthseg_parc_2.0.h5    # cortical parcellation
  synthseg_qc_2.0.h5      # quality control
  synthseg_2.0.h5         # needed with --no-robust
```

**Required SynthSeg Label Files:** Before running the SynthSeg pipeline, verify that the following files are present in the repository:

- `nnUNet/external/SynthSeg/data/labels table.txt`
- `nnUNet/external/SynthSeg/data/synthseg_cortical_labels.txt`

Both files are required for SynthSeg label interpretation and cortical/subcortical anatomical segmentation. Ensure they are available at the specified paths before execution.

By default, [`05_run_synthseg.py`](nnUNet/brain_tumor_reporting/05_run_synthseg.py)
should reads T1n from `imagesTs/` and enables robust segmentation and parcellation.

If necessary, edit its `INPUT_DIR`, `SYNTHSEG_DIR`, `SYNTHSEG_PYTHON`, and
`OUTPUT_DIR`. Keep the SynthSeg `data/` lookup tables with the installation.

## 5. Configure Gemini

Create `nnUNet/brain_tumor_reporting/reporting/gemini/.env` locally:

```dotenv
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=your_available_gemini_model
```

Get a key from [Google AI Studio](https://aistudio.google.com/apikey). The
script requires the `.env` file even if variables are already exported;
existing environment variables take precedence. If `GEMINI_MODEL` is omitted,
the code defaults to `gemini-3.5-flash`, which must be available to your
account. Never commit or share the key. A dry run makes no API call and does
not require the `.env` file.

## 6. Run each pipeline script

Run these commands from `nnUNet/` with the nnU-Net environment activated.
Use the same subject ID throughout.

### 6.1 Multimodel tumor prediction

```bash
python 01_predict_multimodels.py --subject BraTSPED_00005 --dry-run
python 01_predict_multimodels.py --subject BraTSPED_00005 --device cuda
```

**Input:** four images in `imagesTs/` and enabled `MODELS` in `config.py`.
**Output:** each model's `fold_2/predictions/BraTSPED_00005.nii.gz` and
`fold_2/qc_overlays/`. The batch summary is
`nnUNet_results/Dataset202_BraTS/batch_multimodel_prediction_summary.json`.
Inspect the model statuses before continuing; a failure does not necessarily
stop the script. Rerunning replaces selected predictions.

### 6.2 ET-only prediction

```bash
python 02_predict_et_model.py --subject BraTSPED_00005 --dry-run
python 02_predict_et_model.py --subject BraTSPED_00005 --device cuda
```

**Input:** the same complete four-channel case; the model uses T1c (`_0001`).
**Output:** the configured ET model's `fold_2/predictions/` and
`fold_2/qc_overlays/`. Check
`nnUNet_results_ET/Dataset202_BraTS/et_prediction_summary.json` for failures.
Rerunning replaces selected predictions.

### 6.3 Combine predictions

```bash
python 03_compute_ensemble.py --subject BraTSPED_00005 --dry-run
python 03_compute_ensemble.py --subject BraTSPED_00005
```

**Input:** saved predictions from the previous two scripts. The default rule
is `union`; `--rule majority` uses strict majority voting. ET defaults to
`resencunet_l`, `et_resencunet_l_500`, and `primus_v2s` when enabled; NET, CC,
and ED use all enabled multimodal models. Use repeatable `--et-model`,
`--net-model`, `--cc-model`, and `--ed-model` to change class sources. Check
dry-run warnings for missing predictions.

**Output:** `nnUNet_results/Dataset202_BraTS/class_ensembles/` contains
`BraTSPED_00005.nii.gz`, per-class masks in `details/BraTSPED_00005/`,
`qc_overlays/`, and JSON/CSV summaries. This script combines saved masks and
does not accept `--device`.

### 6.4 Brain Parcellation

```bash
python brain_tumor_reporting/05_run_synthseg.py --subject BraTSPED_00005
```

**Input:** `imagesTr/BraTSPED_00005_0000.nii.gz` and SynthSeg weights.
**Output:** `brain_tumor_reporting/outputs/synthseg/` contains the
`BraTSPED_00005_synthseg.nii.gz` segmentation, `_volumes.csv`, `_qc.csv`,
`logs/BraTSPED_00005.log`, and `batch_run_summary.txt`. Complete outputs are
skipped unless `--force` is supplied. Check the log and summary for failures.

### 6.5 Validate alignment

```bash
python brain_tumor_reporting/05_validate_synthseg.py --subject BraTSPED_00005 \
  --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

**Input:** T1n, ensemble prediction, and SynthSeg output. **Output:**
`brain_tumor_reporting/outputs/synthseg/validation/`, including a validation
PNG, label counts CSV, and text report. Inspect alignment visually; this is
not proof of segmentation accuracy.

### 6.6 Compute tumor-anatomy overlap

```bash
python brain_tumor_reporting/07_tumor_anatomical_overlap.py --subject BraTSPED_00005 \
  --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

**Input:** T1n, ensemble prediction, SynthSeg segmentation, and SynthSeg lookup
tables. **Output:**
`brain_tumor_reporting/outputs/tumor_anatomical_overlap/BraTSPED_00005/`
contains overlap and top-affected-region CSV/JSON files. The batch summary is
in the parent directory. Spatial overlap does not establish invasion.

### 6.7 Create the combined visualization

```bash
python brain_tumor_reporting/08_combined_tumor_anatomy_visualization.py \
  --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

**Input:** T1n, ensemble prediction, SynthSeg output, and overlap CSV. **Output:**
`brain_tumor_reporting/outputs/visualization/BraTSPED_00005_combined_tumor_anatomy.png`.

### 6.8 Prepare images for Gemini

```bash
python brain_tumor_reporting/09_prepare_mri_and_segmentation_inputs.py \
  --subject BraTSPED_00005 --seg-dir nnUNet_results/Dataset202_BraTS/class_ensembles
```

**Input:** four `imagesTs/` MRI sequences and the ensemble prediction. **Output:**
`brain_tumor_reporting/reporting/gemini/BraTSPED_00005/llm_inputs/`,
including `01_original_mri/` and `02_tumor_segmentation/` with PNGs and
alignment metadata. Check the console for failures and inspect the images
before sending them to Gemini.

### 6.9 Prepare structured case data

```bash
python brain_tumor_reporting/10_prepare_case_data.py --subject BraTSPED_00005
```

**Input:** prepared images and overlap results; the combined visualization,
SynthSeg QC, and validation report are staged when available. **Output:** under
`brain_tumor_reporting/reporting/gemini/BraTSPED_00005/`:

- `llm_inputs/03_anatomical_visualizations/` and `04_quantitative_data/`.
- `prepared/case_summary.json`, `image_manifest.json`, and
  `gemini_selected_images.json`.

The run summary is
`brain_tumor_reporting/outputs/gemini_case_preparation_summary.json`.
Review the summary, selected images, and source measurements before a live
LLM call.

### 6.10 Generate the Gemini report

```bash
# Check prepared inputs without an API call.
python brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00005 --dry-run

# Default auto mode: 10-image fast set first, then checker correction.
python brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00005 --stage all

# Fast mode only: about 9-10 high-yield images.
python brain_tumor_reporting/11_generate_gemini_report.py \
  --subject BraTSPED_00005 --stage all --image-set fast

# Full 35-37 image set.
python brain_tumor_reporting/11_generate_gemini_report.py \
  --subject BraTSPED_00005 --stage all --image-set full
```

**Input:** the `prepared/` files and selected images. **Output:** in
`brain_tumor_reporting/reporting/gemini/BraTSPED_00005/generated/`:
`BraTSPED_00005_interpretation.md`, `BraTSPED_00005_report.md`,
`BraTSPED_00005.md`, `BraTSPED_00005_report_qc.json`, and the Google upload
manifest. Logs are in `reporting/gemini/logs/`.

Use these commands to run the two stages separately:

```bash
python brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00005 --stage images --image-set fast
python brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00005 --stage report
```

The named `{subject}.md` report keeps the sections checked in
[`04_report_selection.md`](nnUNet/brain_tumor_reporting/reporting/gemini/prompts/04_report_selection.md).
If the synthesized `{subject}_report.md` already exists and the named report
is missing, rebuild it without calling Gemini:

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00005 --gemini-stage select
```

The report stage requires an existing interpretation file. To customize
prompts, edit
[`01_brain_tumor_mri_report.md`](nnUNet/brain_tumor_reporting/reporting/gemini/prompts/01_brain_tumor_mri_report.md)
and
[`02_image_interpretation.md`](nnUNet/brain_tumor_reporting/reporting/gemini/prompts/02_image_interpretation.md).
This script supports Gemini only. Uploaded files are reused only when the
local PNG hash is unchanged.

## 7. Understanding the generated report

The existing [case 00005 named report](nnUNet/brain_tumor_reporting/reporting/gemini/BraTSPED_00005/generated/BraTSPED_00005.md)
is an example of the output, not a validated diagnosis. Generated case files
may be local outputs rather than distributed with the repository.

The synthesized `{subject}_report.md` still contains the full Gemini draft,
including QC and limitations. The named `{subject}.md` report keeps the
sections checked in `04_report_selection.md`:

1. **Examination and available data:** Lists the MRI sequences actually
   supplied.
2. **Findings:** Describes image-based observations, such as location,
   appearance across sequences, surrounding tissue, and mass effect, when
   assessable from the supplied images.
3. **Impression:** Summarizes the principal image-supported findings.
4. **Type:** Gives a provisional radiological category when supported; it is
   not a histopathological diagnosis.
5. **Characterization:** Summarizes available descriptors such as location,
   margins, composition, signal, and visible enhancement.
6. **Grade:** States whether an imaging-based grade impression is supportable
   or cannot be reliably estimated. A definitive grade requires appropriate
   pathological and molecular assessment.
7. **Tumor segmentation and quantitative measurements:** Presents ET, NET,
   CC, ED, TC, and WT voxel counts and volumes from the supplied segmentation.
   TC and WT are composite totals; do not add them to their components.
8. **Anatomical distribution / spatial overlap:** Describes measured overlap
   with anatomical regions. `percent_tumor_in_anatomy` is the percentage of
   the tumor component in a region; `percent_anatomy_occupied` is the
   percentage of that anatomical region overlapped. Neither establishes
   invasion.
9. **Summary:** Briefly integrates the principal findings and limitations.
10. **Any other:** Includes relevant additional context, such as possible
    differentials, reference-report comparison, or requested correlation,
    when available.
11. **Review checklist:** Lists specific findings and measurements for a
    qualified reviewer to verify against the original images and source data.

Report content depends on the available inputs and the LLM response. Review
each section and verify measurements against the source files; an absent
segmentation label does not prove that a finding is absent.

## Using other predictions and changing paths

The workflow is not limited to case 00005 or the ensemble: replace the case
ID in each command, or use a compatible four-class model's
`fold_2/predictions/` directory as `--seg-dir` in steps 6.5-6.8. The directory
must contain `<subject>.nii.gz` with the labels described above. Rerun the
overlap analysis before visualization and case preparation whenever the
prediction source changes, so measurements and images use the same source.
The ET-only model's binary output does not provide all four tumor classes.

The reporting scripts support `--seg-dir`.

These reporting files are in `nnUNet/brain_tumor_reporting/`. Prefer the
documented `--input` and `--seg-dir` overrides when they meet your needs.

## Autonomous reporting pipeline script

From the repository root, use
[`nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh`](nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh)
to run the configured prediction, SynthSeg, overlap, visualization, case
preparation, and optional Gemini stages end to end.

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00005
```

Default Gemini mode is `auto`: start with the 10-image fast set, correct
checker warnings, and fall back to the full image set only if needed.

Fast mode, full mode, report-only regeneration, and multi-subject runs:

```bash
# Fast 10-image reporting
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subjects BraTSPED_00028 BraTSPED_00029 BraTSPED_00032 BraTSPED_00039 \
  --gemini-image-set fast

# Full image set
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00005 --gemini-image-set full

# Inputs already prepared: report generation only
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00017 --gemini-only --gemini-force

# Rebuild the named selected report from an existing synthesized report
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00017 --gemini-stage select

# Dry run or skip Gemini
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subjects BraTSPED_00003 BraTSPED_00005 BraTSPED_00010 \
  --gemini-dry-run

./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --limit 5 --skip-gemini
```

The same command list is in
[`nnUNet/brain_tumor_reporting/COMMANDS.md`](nnUNet/brain_tumor_reporting/COMMANDS.md).
Run `-h` or `--help` for all selection and pipeline options.
