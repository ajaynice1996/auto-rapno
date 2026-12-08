# auto-rapno

![BraTSPED 00002 combined tumor anatomy](asserts/BraTSPED_00002_combined_tumor_anatomy.png)

Agentic AI implementation of the RAPNO-directed image analysis

## Organized Pipeline Entry

Run full baseline pipeline (demo):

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
