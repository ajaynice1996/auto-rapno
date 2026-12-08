# nnU-Net

nnU-Net is a semantic segmentation framework that automatically adapts its pipeline to a dataset. It analyzes the training data, creates a dataset fingerprint, configures suitable U-Net variants, and provides an end-to-end workflow from preprocessing to training, model selection, and inference.

It is primarily designed for supervised biomedical image segmentation, but it also works well as a strong baseline and development framework for researchers working on new segmentation methods.

If you are looking for nnU-Net v1, use the [v1 branch](https://github.com/MIC-DKFZ/nnUNet/tree/nnunetv1). If you are migrating from v1, start with the [TLDR migration guide](documentation/tldr_migration_guide_from_v1.md).

![nnU-Net overview](documentation/assets/nnU-Net_overview.png)

## Start Here

- First-time setup: [Installation and setup](documentation/getting-started/installation-and-setup.md)
- First run on your own data: [Getting Started](documentation/getting-started/README.md)
- Task-oriented docs: [How-to Guides](documentation/how-to/README.md)
- Formats, commands, and configuration details: [Reference](documentation/reference/README.md)
- Concepts and rationale: [Explanation](documentation/explanation/README.md)

## Quick Install

Install PyTorch for your hardware first, then install nnU-Net:

```bash
pip install nnunetv2
```

For the full setup, including `nnUNet_raw`, `nnUNet_preprocessed`, and `nnUNet_results`, see [Installation and setup](documentation/getting-started/installation-and-setup.md).

## Documentation

Start with the [documentation home](documentation/README.md).

Useful entry points:

- New users: [Getting Started](documentation/getting-started/README.md)
- Dataset preparation: [Prepare a dataset](documentation/how-to/prepare-a-dataset.md)
- Training workflow: [Train models](documentation/how-to/train-models.md)
- Inference workflow: [Run inference](documentation/how-to/run-inference.md)
- Recommended residual encoder presets: [Residual Encoder Presets in nnU-Net](documentation/resenc_presets.md)
- Finetuning from nnssl self-supervised checkpoints: [Finetune from nnssl checkpoints](documentation/finetuning_from_nnssl_checkpoints.md)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)

## Scope

nnU-Net is built for supervised semantic segmentation. It supports 2D and 3D data, arbitrary channel definitions, multiple image formats, and dataset-specific adaptation of preprocessing and network configuration.

It performs particularly well in training-from-scratch settings such as biomedical datasets, challenge datasets, and non-standard imaging problems where off-the-shelf natural-image pretrained models are often a poor fit.

For a concise overview of the design, see [How nnU-Net works](documentation/explanation/how-nnunet-works.md).

## Citation

Please cite the following paper when using nnU-Net:

```text
Isensee, F., Jaeger, P. F., Kohl, S. A., Petersen, J., & Maier-Hein, K. H. (2021).
nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation.
Nature Methods, 18(2), 203-211.
```

Additional recent work on residual encoder presets and benchmarking:

- [nnU-Net Revisited: A Call for Rigorous Validation in 3D Medical Image Segmentation](https://arxiv.org/pdf/2404.09556.pdf)

## Project Notes

- nnU-Net v2 is a complete reimplementation of the original nnU-Net with improved code structure and extensibility.
- Not every dataset creates every configuration. For example, the cascade is only generated when the dataset characteristics justify it.
- Detailed historical changes are summarized in [What is different in v2?](documentation/changelog.md).

# Acknowledgements
<img src="documentation/assets/HI_Logo.png" height="100px" />

<img src="documentation/assets/dkfz_logo.png" height="100px" />

nnU-Net is developed and maintained by the Applied Computer Vision Lab (ACVL) of [Helmholtz Imaging](http://helmholtz-imaging.de)
and the [Division of Medical Image Computing](https://www.dkfz.de/en/mic/index.php) at the
[German Cancer Research Center (DKFZ)](https://www.dkfz.de/en/index.html).

---

# BraTS-PED Standalone Prediction and Ensemble Workflows

Run commands for autorapno:

```bash
cd ~/Documents/auto-rapno/nnUNet
source .venv/bin/activate
``>

## 1. Input files

Place four-channel test NIfTI images in:

```text
nnUNet_raw/Dataset202_BraTS/imagesTs/
``>

Example for one subject:

```text
BraTSPED_00003_0000.nii.gz  # T1n
BraTSPED_00003_0001.nii.gz  # T1c
BraTSPED_00003_0002.nii.gz  # T2f
BraTSPED_00003_0003.nii.gz  # T2w
``>

Short IDs such as `BraTSPED_0003` are automatically normalized to `BraTSPED_00003`.

## 2. Place and register models

### Four-sequence multimodal models

Add enabled nnU-Net v2 entries to `MODELS` in `config.py`:

```python
{
    "key": "resencunet_l",
    "display_name": "ResEncUNet-L",
    "framework": "nnunetv2",
    "model_dir": NNUNET_RESULTS_ROOT / "nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres",
    "folds": (2,),
    "checkpoint": "checkpoint_best.pth",
    "enabled": True,
}
``>

Each model directory must contain:

```text
<model_directory>/
  dataset.json
  plans.json
  fold_2/checkpoint_best.pth
``>

Configured multimodal keys:

```text
nnunet_baseline
resencunet_l
primus_v2s
primus_v3s
``>

### T1c-only ET model

Add enabled T1c-only nnU-Net v2 entries to `ET_MODELS` in `config.py`:

```python
{
    "key": "et_resencunet_l_500",
    "display_name": "ET-only ResEncUNet-L (500 epochs, T1c)",
    "framework": "nnunetv2",
    "modality": "t1c",
    "channel_suffix": "_0001",
    "output_classes": {0: "background", 1: "ET"},
    "model_dir": REPO_ROOT
                 / "nnUNet_results_ET"
                 / "Dataset202_BraTS"
                 / "nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres",
    "folds": (2,),
    "checkpoint": "checkpoint_best.pth",
    "enabled": True,
}
``>

The T1c-only model uses `_0001.nii.gz` and produces label `1` for ET.

## 3. Independent four-sequence prediction

`predict_multimodels.py` runs selected models independently. It does not create an ensemble.

### Dry run

```bash
python predict_multimodels.py --subject BraTSPED_00003 --dry-run
``>

### One subject

```bash
python predict_multimodels.py --subject BraTSPED_00003
``>

### Multiple subjects

```bash
python predict_multimodels.py \
  --subjects BraTSPED_00003 BraTSPED_00005 BraTSPED_00010
``>

### All subjects

```bash
python predict_multimodels.py --all
``>

### Selected models

```bash
python predict_multimodels.py \
  --subject BraTSPED_00003 \
  --model resencunet_l \
  --model primus_v2s
``>

Repeat `--model` for every model to run.

### Device and worker options

```bash
python predict_multimodels.py --subject BraTSPED_00003 --device cuda
python predict_multimodels.py --subject BraTSPED_00003 --device cpu
python predict_multimodels.py --subject BraTSPED_00003 --npp 4 --nps 4
python predict_multimodels.py --subject BraTSPED_00003 --disable-tta
python predict_multimodels.py --subject BraTSPED_00003 --checkpoint checkpoint_final.pth
python predict_multimodels.py --subject BraTSPED_00003 --no-overlay
``>

- `--npp`: preprocessing workers
- `--nps`: segmentation export workers
- `--disable-tta`: disables test-time mirroring
- `--checkpoint`: overrides the configured checkpoint
- `--no-overlay`: skips four-class QC image generation

Predictions are written to:

```text
<model_directory>/fold_2/predictions/<subject>.nii.gz
``>

QC overlays are written to:

```text
<model_directory>/fold_2/qc_overlays/<subject>_fourclass_overlay.png
``>

Each QC overlay contains:

- Top row: T1n MRI only
- Bottom row: MRI with ET, NET, CC, and ED labels
- Axial, coronal, and sagittal views

## 4. T1c-only ET prediction

`predict_et_model.py` uses only `_0001.nii.gz` (T1c).

### Default input and subject

```bash
python predict_et_model.py --subject BraTSPED_00003
``>

### Custom input folder

```bash
python predict_et_model.py \
  --input nnUNet_raw/Dataset202_BraTS/imagesTs \
  --subject BraTSPED_00003
``>

### Selected models and subjects

```bash
python predict_et_model.py --subject BraTSPED_00003 --model et_resencunet_l_500
python predict_et_model.py --subjects BraTSPED_00003 BraTSPED_00005
python predict_et_model.py --all
``>

### Options

```bash
python predict_et_model.py --subject BraTSPED_00003 --dry-run
python predict_et_model.py --subject BraTSPED_00003 --device cuda
python predict_et_model.py --subject BraTSPED_00003 --validate
python predict_et_model.py --subject BraTSPED_00003 --no-overlay
python predict_et_model.py --subject BraTSPED_00003 --disable-tta
``>

ET output format:

```text
0 = background
1 = ET
``>

Files are written under:

```text
nnUNet_results_ET/Dataset202_BraTS/<model-folder>/fold_2/predictions/
nnUNet_results_ET/Dataset202_BraTS/<model-folder>/fold_2/qc_overlays/
``>

## 5. Class-specific ensemble

`predict_ensemble.py` reads saved predictions and does not run model inference. This makes union and majority-vote experiments fast.

### Verify available source predictions

```bash
python predict_ensemble.py --subject BraTSPED_00003 --dry-run
``>

### Default union ensemble

```bash
python predict_ensemble.py --subject BraTSPED_00003
``>

### Multiple subjects or all subjects

```bash
python predict_ensemble.py --subjects BraTSPED_00003 BraTSPED_00005
python predict_ensemble.py --all
``>

## 6. Default ensemble sources

ET:

```text
resencunet_l
et_resencunet_l_500
primus_v2s
``>

NET, CC, and ED:

```text
nnunet_baseline
resencunet_l
primus_v2s
primus_v3s
``>

## 7. Fusion rules

Use one rule for every class:

```bash
python predict_ensemble.py --subject BraTSPED_00003 --rule union
python predict_ensemble.py --subject BraTSPED_00003 --rule majority
``>

Use rules for individual classes:

```bash
python predict_ensemble.py --subject BraTSPED_00003 --et-rule union
python predict_ensemble.py --subject BraTSPED_00003 --net-rule majority
python predict_ensemble.py --subject BraTSPED_00003 --cc-rule union --ed-rule majority
``>

A voxel is included by:

- `union`: at least one source predicts the class
- `majority`: at least half of the sources plus one predict the class

## 8. Select sources independently

### ET sources

```bash
python predict_ensemble.py \
  --subject BraTSPED_00003 \
  --et-model resencunet_l \
  --et-model et_resencunet_l_500 \
  --et-model primus_v2s
``>

### NET, CC, and ED sources

```bash
python predict_ensemble.py \
  --subject BraTSPED_00003 \
  --net-model resencunet_l \
  --net-model primus_v2s \
  --cc-model resencunet_l \
  --cc-model primus_v2s \
  --ed-model resencunet_l \
  --ed-model primus_v3s
``>

Repeat a class option for every desired source.

## 9. Ensemble validation and overlays

```bash
python predict_ensemble.py --subject BraTSPED_00003 --validate
python predict_ensemble.py --subject BraTSPED_00003 --no-overlay
``>

Outputs:

```text
nnUNet_results/Dataset202_BraTS/class_ensembles/<subject>.nii.gz
nnUNet_results/Dataset202_BraTS/class_ensembles/details/<subject>/
nnUNet_results/Dataset202_BraTS/class_ensembles/ensemble_summary.json
nnUNet_results/Dataset202_BraTS/class_ensembles/ensemble_summary.csv
nnUNet_results/Dataset202_BraTS/class_ensembles/qc_overlays/<subject>_ensemble_overlay.png
``>

Per-class masks are named by the selected rule:

```text
ET_union.nii.gz
NET_majority.nii.gz
CC_union.nii.gz
ED_union.nii.gz
``>

## 10. Lower-computation workflow

For a focused experiment, predict only required multimodal models:

```bash
python predict_multimodels.py \
  --subject BraTSPED_00003 \
  --model resencunet_l \
  --model primus_v2s \
  --model primus_v3s

python predict_et_model.py --subject BraTSPED_00003

python predict_ensemble.py \
  --subject BraTSPED_00003 \
  --et-model resencunet_l \
  --et-model et_resencunet_l_500 \
  --et-model primus_v2s \
  --net-rule majority \
  --cc-rule majority \
  --ed-rule majority
``>

## 11. Complete option reference

### `predict_multimodels.py`

```text
--input INPUT
--subject SUBJECT
--subjects SUBJECT [SUBJECT ...]
--all
--model MODEL               Repeat for each selected model
--device {cuda,cpu,mps}
--npp N
--nps N
--checkpoint FILE
--disable-tta
--dry-run
--validate
--no-overlay
``>

### `predict_et_model.py`

```text
--input INPUT
--subject SUBJECT
--subjects SUBJECT [SUBJECT ...]
--all
--model MODEL               Repeat for each selected ET model
--device {cuda,cpu,mps}
--npp N
--nps N
--checkpoint FILE
--disable-tta
--dry-run
--validate
--no-overlay
``>

### `predict_ensemble.py`

```text
--input INPUT
--subject SUBJECT
--subjects SUBJECT [SUBJECT ...]
--all
--rule {union,majority}
--et-rule {union,majority}
--net-rule {union,majority}
--cc-rule {union,majority}
--ed-rule {union,majority}
--et-model MODEL            Repeat for each ET source
--net-model MODEL           Repeat for each NET source
--cc-model MODEL            Repeat for each CC source
--ed-model MODEL            Repeat for each ED source
--validate
--no-overlay
--dry-run
```

---

# Unified One-Command Ensemble Workflow

Use `predict_configured_ensembles.py` to run required predictions and immediately build the final class-specific ensemble.

## Default run

```bash
python predict_configured_ensembles.py --subject BraTSPED_00003
```

The default run reuses saved predictions, runs missing four-sequence and T1c-only ET predictions, and creates a union ensemble.

## Subject selection

```bash
python predict_configured_ensembles.py --subject BraTSPED_00003
python predict_configured_ensembles.py --subjects BraTSPED_00003 BraTSPED_00005
python predict_configured_ensembles.py --all
```

## Main modes

```bash
python predict_configured_ensembles.py --subject BraTSPED_00003 --dry-run
python predict_configured_ensembles.py --subject BraTSPED_00003 --ensemble-only
python predict_configured_ensembles.py --subject BraTSPED_00003 --recompute
python predict_configured_ensembles.py --subject BraTSPED_00003 --no-et
```

- `--dry-run`: validate options without running inference or ensemble construction
- `--ensemble-only`: reuse predictions and skip inference
- `--recompute`: rerun selected predictions even when files exist
- `--no-et`: skip dedicated T1c-only ET prediction

## Prediction model selection

Four-sequence models:

```bash
python predict_configured_ensembles.py \
  --subject BraTSPED_00003 \
  --model resencunet_l \
  --model primus_v2s
```

T1c-only ET models:

```bash
python predict_configured_ensembles.py \
  --subject BraTSPED_00003 \
  --et-model et_resencunet_l_500
```

## Fusion rules

```bash
python predict_configured_ensembles.py --subject BraTSPED_00003 --rule union
python predict_configured_ensembles.py --subject BraTSPED_00003 --rule majority
```

Per-class rules:

```bash
python predict_configured_ensembles.py \
  --subject BraTSPED_00003 \
  --et-rule union \
  --net-rule majority \
  --cc-rule majority \
  --ed-rule union
```

## Ensemble source selection

```bash
python predict_configured_ensembles.py \
  --subject BraTSPED_00003 \
  --et-ensemble-model resencunet_l \
  --et-ensemble-model et_resencunet_l_500 \
  --et-ensemble-model primus_v2s \
  --net-ensemble-model resencunet_l \
  --net-ensemble-model primus_v2s \
  --cc-ensemble-model resencunet_l \
  --cc-ensemble-model primus_v2s \
  --ed-ensemble-model resencunet_l \
  --ed-ensemble-model primus_v3s
```

## Other options

```bash
python predict_configured_ensembles.py --subject BraTSPED_00003 --device cuda
python predict_configured_ensembles.py --subject BraTSPED_00003 --npp 4 --nps 4
python predict_configured_ensembles.py --subject BraTSPED_00003 --disable-tta
python predict_configured_ensembles.py --subject BraTSPED_00003 --validate
python predict_configured_ensembles.py --subject BraTSPED_00003 --no-overlay
```

## Unified option reference

```text
--input INPUT
--subject SUBJECT
--subjects SUBJECT [SUBJECT ...]
--all
--model MODEL
--et-model MODEL
--run-et
--no-et
--ensemble-only
--recompute
--rule {union,majority}
--et-rule {union,majority}
--net-rule {union,majority}
--cc-rule {union,majority}
--ed-rule {union,majority}
--et-ensemble-model MODEL
--net-ensemble-model MODEL
--cc-ensemble-model MODEL
--ed-ensemble-model MODEL
--device {cuda,cpu,mps}
--npp N
--nps N
--disable-tta
--validate
--no-overlay
--dry-run
```

```bash
cd nnUNet

#Prediction of multiple models
python 01_predict_multimodels.py --subject BraTSPED_00003 --device cuda
#Prediction of ET model
python 02_predict_et_model.py --subject BraTSPED_00003 --device cuda
#Prediction of Ensemble
python 03_compute_ensemble.py --subject BraTSPED_00003 --device cuda

#Brain parcellation of T1n scan from test fodler -- set path to input test folder
python nnUNet/brain_tumor_reporting/05_run_synthseg.py --subject BraTSPED_00003
python nnUNet/brain_tumor_reporting/05_validate_synthseg.py --subject BraTSPED_00003

#Compute anatomical overlap with prediction
python nnUNet/brain_tumor_reporting/07_tumor_anatomical_overlap.py --subject BraTSPED_00003
python nnUNet/brain_tumor_reporting/08_combined_tumor_anatomy_visualization.py --subject BraTSPED_00003

#Prepare inputs images required for gemini
python nnUNet/brain_tumor_reporting/09_prepare_mri_and_segmentation_inputs.py --subject BraTSPED_00003

#Prepare .json files required
python nnUNet/brain_tumor_reporting/10_prepare_case_data.py --subject BraTSPED_00003

#Prepare and generate the report by gemini in three stages.
#Read for commands nnUNet/gemini_report.txt
python nnUNet/brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00003 --dry-run

python nnUNet/brain_tumor_reporting/11_generate_gemini_report.py \
    --subject BraTSPED_00010 \
    --stage all

python nnUNet/brain_tumor_reporting/11_generate_gemini_report.py --subject BraTSPED_00010 --stage report

Note - You can refine the sections required in the report by selecting the required sections.
```