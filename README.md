# auto-rapno

![BraTSPED 00005 tumor segmentation and anatomical overlap](asserts/BraTSPED_00005_combined_tumor_anatomy.png)

Agentic AI implementation of RAPNO-directed image analysis: tumor segmentation,
SynthSeg brain parcellation, anatomical overlap, and Gemini-assisted reporting.

> **Research use only.** Outputs require independent review by a qualified
> professional and are not a clinical diagnosis.

## Overview

Run the numbered scripts in order for the same subject. This guide uses
`BraTSPED_00005`; replace it throughout with your case ID. The case preparation
script discovers IDs in the `BraTSPED_<digits>` format. Commands after setup
are run from the `nnUNet/` directory.

You need co-registered NIfTI MRI images, compatible trained tumor models,
SynthSeg weights, and separate Python environments for nnU-Net and SynthSeg.
Gemini requires an API key and network access only when making live calls.

The image above illustrates the case 00005 visualization, with tumor overlays
and an anatomical overlap table. The workflow below generates predictions and
uses them for analysis and reporting. Results depend on the input case and
prediction source and may differ from this illustration.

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

export nnUNet_raw="$PWD/nnUNet_raw"
export nnUNet_preprocessed="$PWD/nnUNet_preprocessed"
export nnUNet_results="$PWD/nnUNet_results"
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
  imagesTr/                          # SynthSeg and reporting inputs
    BraTSPED_00005_0000.nii.gz
    BraTSPED_00005_0001.nii.gz
    BraTSPED_00005_0002.nii.gz
    BraTSPED_00005_0003.nii.gz
  labelsTr/                          # optional reference masks
    BraTSPED_00005.nii.gz
```

Use the **same images** for each case in both image directories. Alternatively,
keep them in `imagesTr/` and add
`--input nnUNet_raw/Dataset202_BraTS/imagesTr` to **each** of scripts 01, 02,
and 03. This override does not change the reporting scripts' input path.

Predictions must use 0 for background, 1 for ET, 2 for NET, 3 for CC, and 4
for ED. The commands below pass the ensemble output to reporting with
`--seg-dir`; without that option, the reporting scripts use `labelsTr/`.

## 3. Place the tumor models

Edit [`nnUNet/config.py`](nnUNet/config.py) to match your trained models.
The current enabled entries expect:

```text
nnUNet/nnUNet_results/Dataset202_BraTS/
  nnUNetTrainer__nnUNetPlans__3d_fullres/                 # nnunet_baseline
  nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/      # resencunet_l
  nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres/     # primus_v2s
  nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres/     # primus_v3s

nnUNet/nnUNet_results_ET/Dataset202_BraTS/
  nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/
                                                           # et_resencunet_l_500
```

Each configured folder needs `dataset.json`, `plans.json`, and
`fold_2/checkpoint_best.pth` for the current configuration. Keep any other
files required by the trained model. The first four models use all sequences;
the ET-only model uses T1c. Update `model_dir`, `folds`, `checkpoint`, and
`enabled` in `MODELS` or `ET_MODELS` if your setup differs. Select individual
enabled models using `--model <key>`.

These are project-specific Dataset202_BraTS trained models. This repository
does not provide a download link for these checkpoints: obtain compatible
weights from the project/model owner or train them. Generic nnU-Net or SynthSeg
weights are not replacements.

## 4. Set up SynthSeg

The SynthSeg source is in
[`nnUNet/external/SynthSeg/`](nnUNet/external/SynthSeg/). The wrapper expects
its own Python executable at
`nnUNet/external/SynthSeg/.venv_synthseg/bin/python`. Upstream SynthSeg uses
legacy Python and TensorFlow versions, so do not install it into the nnU-Net
environment. With Python 3.8 installed, run from `nnUNet/`:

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

By default, [`05_run_synthseg.py`](nnUNet/brain_tumor_reporting/05_run_synthseg.py)
reads T1n from `imagesTr/` and enables robust segmentation and parcellation.
If necessary, edit its `INPUT_DIR`, `SYNTHSEG_DIR`, `SYNTHSEG_PYTHON`, and
`OUTPUT_DIR`. Keep the SynthSeg `data/` lookup tables with the installation.
If you change an output path, also update downstream scripts that read it.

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

Live image interpretation uploads selected MRI-derived images and sends image
metadata to Google. Report generation sends the structured case summary and
image interpretation. Use only data you are authorized to send, with
appropriate de-identification and provider agreements. API usage may incur
charges.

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

### 6.4 Run SynthSeg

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

**Input:** four `imagesTr/` MRI sequences and the ensemble prediction. **Output:**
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

# Upload selected images, interpret them, then generate the report.
python brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00005 --stage all
```

**Input:** the `prepared/` files and selected images. **Output:** in
`brain_tumor_reporting/reporting/gemini/BraTSPED_00005/generated/`:
`01_image_interpretation.md`, `02_brain_mri_research_report.md`, and the
Google upload manifest. Logs are in `reporting/gemini/logs/`.

Use these commands to run the two stages separately:

```bash
python brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00005 --stage images
python brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00005 --stage report
```

The report stage requires an existing
`01_image_interpretation.md`. To customize report sections, edit
[`01_brain_tumor_mri_report.md`](nnUNet/brain_tumor_reporting/reporting/gemini/prompts/01_brain_tumor_mri_report.md).
The image interpretation prompt is `IMAGE_PROMPT` in
[`11_generate_gemini_report.py`](nnUNet/brain_tumor_reporting/11_generate_gemini_report.py).
This script supports Gemini only. It reuses image-upload references by local
path on later runs, even if an image's contents change; review the saved
`google_uploaded_image_manifest.json` before reusing updated images.

## 7. Understanding the generated report

The existing [case 00005 research draft](nnUNet/brain_tumor_reporting/reporting/gemini/BraTSPED_00005/generated/02_brain_mri_research_report.md)
is an example of the output, not a validated diagnosis. Generated case files
may be local outputs rather than distributed with the repository. The report
contains the following major parts:

1. **Examination and available data:** Lists the MRI sequences, computational
   inputs, and any supplied clinical or acquisition information.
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
7. **Summary:** Briefly integrates the principal findings and limitations.
8. **Any other:** Includes relevant additional context, such as possible
   differentials, reference-report comparison, or requested correlation,
   when available.
9. **Tumor segmentation and quantitative measurements:** Presents ET, NET,
   CC, ED, TC, and WT voxel counts and volumes from the supplied segmentation.
   TC and WT are composite totals; do not add them to their components.
10. **Anatomical distribution / spatial overlap:** Describes measured overlap
    with anatomical regions. `percent_tumor_in_anatomy` is the percentage of
    the tumor component in a region; `percent_anatomy_occupied` is the
    percentage of that anatomical region overlapped. Neither establishes
    invasion.
11. **Image, segmentation, and anatomical QC:** Summarizes available image
    quality, alignment, mask, and SynthSeg QC observations. QC is not
    diagnostic confidence.
12. **Limitations and data discrepancies:** Identifies missing information,
    image or segmentation uncertainty, and disagreements between sources.
13. **Review checklist:** Lists specific findings and measurements for a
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

The reporting scripts also support reference data in `labelsTr/` when
`--seg-dir` is omitted; this is their actual default even where `--help`
mentions `labelsTr_all`.

There is no single global path setting for all stages. If you change a path,
update downstream readers as well:

| File | Settings to check |
| --- | --- |
| `config.py` | `INPUT_SUBFOLDER`, `MODELS`, `ET_MODELS`, `DATASET_NAME`, `GROUND_TRUTH_FOLDER` for scripts 01-03. |
| `05_run_synthseg.py` | `INPUT_DIR`, `SYNTHSEG_DIR`, `SYNTHSEG_PYTHON`, `OUTPUT_DIR`. |
| `05_validate_synthseg.py` | `IMAGES_DIR`, `LABELS_DIR`, `SYNTHSEG_DIR`, `OUTPUT_DIR`. |
| `07_tumor_anatomical_overlap.py` | `T1_DIR`, `TUMOR_DIR`, `SYNTHSEG_DIR`, `OUTPUT_DIR`, lookup-table discovery. |
| `08_combined_tumor_anatomy_visualization.py` | `IMAGE_DIR`, `LABEL_DIR`, `SYNTHSEG_DIR`, `OVERLAP_DIR`, `OUTPUT_DIR`. |
| `09_prepare_mri_and_segmentation_inputs.py` | `DATASET_DIR`, `IMAGE_DIR`, `MASK_DIR`, and Gemini output paths. |
| `10_prepare_case_data.py` | `MRI_DIR`, `OVERLAP_ROOT`, `SYNTHSEG_ROOT`, `VISUALIZATION_ROOT`, `GEMINI_ROOT`. |
| `11_generate_gemini_report.py` | `GEMINI_ROOT`, prompt paths, and `.env` location. |

These reporting files are in `nnUNet/brain_tumor_reporting/`. Prefer the
documented `--input` and `--seg-dir` overrides when they meet your needs.
