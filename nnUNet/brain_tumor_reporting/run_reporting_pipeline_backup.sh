
#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  cat <<'EOF'
Usage:
  run_reporting_pipeline.sh [SELECTION] [OPTIONS]

Selection (choose exactly one):
  --subject ID                  Run one subject
  --subjects ID1 ID2 ...        Run multiple explicit subjects
  --limit N                     Run first N discovered subjects
  --all                         Run all discovered subjects

Options:
  --python PATH                 Python executable (default: nnUNet/.venv/bin/python)
  --prediction-input PATH       MRI input directory for nnU-Net prediction
                                (default: nnUNet_raw/Dataset202_BraTS/imagesTr_all)
  --prediction-device DEVICE    cuda or cpu (default: cuda)
  --seg-dir PATH                Override ensemble segmentation directory
                                (default: nnUNet_results/prediction)
  --gemini-stage STAGE          all, images, or report (default: all)
  --gemini-dry-run              Pass --dry-run to Gemini
  --skip-gemini                 Skip Gemini report generation
  -h, --help                    Show this help

Pipeline order:
  1) predict_configured_models.py
     - Runs the four configured nnU-Net models
     - Generates the ensemble
     - Does NOT run validation
  2) 05_run_synthseg.py
  3) 05_validate_synthseg.py
  4) 07_tumor_anatomical_overlap.py
  5) 08_combined_tumor_anatomy_visualization.py
  6) 09_prepare_mri_and_segmentation_inputs.py
  7) 10_prepare_case_data.py
  8) 11_generate_gemini_report.py (per subject)

Examples:
  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
      --subject BraTSPED_00010

  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
      --subjects BraTSPED_00003 BraTSPED_00005 BraTSPED_00010 \
      --gemini-dry-run

  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
      --subjects BraTSPED_00003 BraTSPED_00005 BraTSPED_00010 \
      --prediction-input ./nnUNet_raw/Dataset202_BraTS/imagesTs \
      --prediction-device cuda \
      --skip-gemini

  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
      --limit 5 --skip-gemini
EOF
}

log() {
  printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"
}

err_trap() {
  local exit_code=$?
  log "ERROR at line ${BASH_LINENO[0]}: ${BASH_COMMAND}"
  exit "$exit_code"
}
trap err_trap ERR

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NNUNET_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PROJECT_ROOT="$(cd "$NNUNET_ROOT/.." && pwd)"

# ---------------------------------------------------------------------
# Configuration defaults
# ---------------------------------------------------------------------

subject=""
limit=""
all=false
subjects=()

python_cmd=""
prediction_input_dir=""
prediction_device="cuda"

seg_dir=""
seg_dir_explicit=false

gemini_stage="all"
gemini_dry_run=false
skip_gemini=false

# ---------------------------------------------------------------------
# Parse arguments
# ---------------------------------------------------------------------

while [[ $# -gt 0 ]]; do
  case "$1" in
    --subject)
      [[ $# -ge 2 ]] || { echo "Missing value for --subject"; exit 1; }
      subject="$2"
      shift 2
      ;;

    --subjects)
      shift
      while [[ $# -gt 0 && "$1" != --* ]]; do
        subjects+=("$1")
        shift
      done
      ;;

    --limit)
      [[ $# -ge 2 ]] || { echo "Missing value for --limit"; exit 1; }
      limit="$2"
      shift 2
      ;;

    --all)
      all=true
      shift
      ;;

    --python)
      [[ $# -ge 2 ]] || { echo "Missing value for --python"; exit 1; }
      python_cmd="$2"
      shift 2
      ;;

    --prediction-input)
      [[ $# -ge 2 ]] || { echo "Missing value for --prediction-input"; exit 1; }
      prediction_input_dir="$2"
      shift 2
      ;;

    --prediction-device)
      [[ $# -ge 2 ]] || { echo "Missing value for --prediction-device"; exit 1; }
      prediction_device="$2"
      shift 2
      ;;

    --seg-dir)
      [[ $# -ge 2 ]] || { echo "Missing value for --seg-dir"; exit 1; }
      seg_dir="$2"
      seg_dir_explicit=true
      shift 2
      ;;

    --gemini-stage)
      [[ $# -ge 2 ]] || { echo "Missing value for --gemini-stage"; exit 1; }
      gemini_stage="$2"
      shift 2
      ;;

    --gemini-dry-run)
      gemini_dry_run=true
      shift
      ;;

    --skip-gemini)
      skip_gemini=true
      shift
      ;;

    -h|--help)
      usage
      exit 0
      ;;

    *)
      echo "Unknown argument: $1"
      usage
      exit 1
      ;;
  esac
done

# ---------------------------------------------------------------------
# Validate selection
# ---------------------------------------------------------------------

selection_count=0

[[ -n "$subject" ]] && ((selection_count+=1))
[[ ${#subjects[@]} -gt 0 ]] && ((selection_count+=1))
[[ -n "$limit" ]] && ((selection_count+=1))
[[ "$all" == true ]] && ((selection_count+=1))

if [[ "$selection_count" -ne 1 ]]; then
  echo "ERROR: Choose exactly one selection mode:"
  echo "  --subject | --subjects | --limit | --all"
  usage
  exit 1
fi

case "$gemini_stage" in
  all|images|report) ;;
  *)
    echo "Invalid --gemini-stage: $gemini_stage"
    exit 1
    ;;
esac

case "$prediction_device" in
  cuda|cpu) ;;
  *)
    echo "Invalid --prediction-device: use cuda or cpu"
    exit 1
    ;;
esac

# ---------------------------------------------------------------------
# Select Python environment
# ---------------------------------------------------------------------

if [[ -z "$python_cmd" ]]; then
  if [[ -x "$NNUNET_ROOT/.venv/bin/python" ]]; then
    python_cmd="$NNUNET_ROOT/.venv/bin/python"
  elif [[ -x "$PROJECT_ROOT/.venv/bin/python" ]]; then
    python_cmd="$PROJECT_ROOT/.venv/bin/python"
  else
    python_cmd="python3"
  fi
fi

if [[ "$python_cmd" == */* ]]; then
  [[ -x "$python_cmd" ]] || {
    echo "Python executable not found or not executable: $python_cmd"
    exit 1
  }
else
  command -v "$python_cmd" >/dev/null 2>&1 || {
    echo "Python executable not found: $python_cmd"
    exit 1
  }
fi

# ---------------------------------------------------------------------
# Prediction configuration
# ---------------------------------------------------------------------

prediction_script="$NNUNET_ROOT/predict_configured_models.py"
prediction_output_dir="$NNUNET_ROOT/nnUNet_results/prediction"

image_dir="$NNUNET_ROOT/nnUNet_raw/Dataset202_BraTS/imagesTr"

if [[ -z "$prediction_input_dir" ]]; then
  prediction_input_dir="$image_dir"
fi

if [[ ! -f "$prediction_script" ]]; then
  echo "Prediction script not found: $prediction_script"
  exit 1
fi

if [[ ! -d "$prediction_input_dir" ]]; then
  echo "Prediction input directory not found: $prediction_input_dir"
  exit 1
fi

if [[ ! -d "$image_dir" ]]; then
  echo "Cannot find subject discovery directory: $image_dir"
  exit 1
fi

# ---------------------------------------------------------------------
# Discover subjects from imagesTr
# ---------------------------------------------------------------------

mapfile -t discovered_subjects < <(
  find "$image_dir" -maxdepth 1 -type f -name '*_0000.nii.gz' -printf '%f\n' \
    | sed 's/_0000\.nii\.gz$//' \
    | sort
)

if [[ ${#discovered_subjects[@]} -eq 0 ]]; then
  echo "No subjects discovered in: $image_dir"
  exit 1
fi

contains_subject() {
  local needle="$1"
  local item

  for item in "${discovered_subjects[@]}"; do
    if [[ "$item" == "$needle" ]]; then
      return 0
    fi
  done

  return 1
}

selected_subjects=()

if [[ -n "$subject" ]]; then
  selected_subjects=("$subject")

elif [[ ${#subjects[@]} -gt 0 ]]; then
  selected_subjects=("${subjects[@]}")

elif [[ -n "$limit" ]]; then
  if ! [[ "$limit" =~ ^[0-9]+$ ]] || [[ "$limit" -lt 1 ]]; then
    echo "--limit must be a positive integer"
    exit 1
  fi

  if [[ "$limit" -gt ${#discovered_subjects[@]} ]]; then
    limit=${#discovered_subjects[@]}
  fi

  selected_subjects=("${discovered_subjects[@]:0:limit}")

else
  selected_subjects=("${discovered_subjects[@]}")
fi

# De-duplicate while preserving order.
unique_subjects=()

for s in "${selected_subjects[@]}"; do
  skip=false

  for u in "${unique_subjects[@]}"; do
    if [[ "$u" == "$s" ]]; then
      skip=true
      break
    fi
  done

  if [[ "$skip" == false ]]; then
    unique_subjects+=("$s")
  fi
done

selected_subjects=("${unique_subjects[@]}")

# Validate selected subjects against imagesTr.
for s in "${selected_subjects[@]}"; do
  if ! contains_subject "$s"; then
    echo "Subject not found in imagesTr: $s"
    exit 1
  fi
done

# ---------------------------------------------------------------------
# Build subject-selection arguments for downstream scripts
# ---------------------------------------------------------------------

selection_args=()

if [[ -n "$subject" ]]; then
  selection_args=(--subject "$subject")

elif [[ ${#subjects[@]} -gt 0 ]]; then
  selection_args=(--subjects "${selected_subjects[@]}")

elif [[ -n "$limit" ]]; then
  selection_args=(--limit "$limit")

else
  selection_args=(--all)
fi

# ---------------------------------------------------------------------
# Configure segmentation directory
# ---------------------------------------------------------------------

if [[ "$seg_dir_explicit" == true ]]; then
  if [[ ! -d "$seg_dir" ]]; then
    echo "Segmentation directory override not found: $seg_dir"
    exit 1
  fi
else
  # Use the newly generated ensemble as the tumor segmentation input.
  seg_dir="$prediction_output_dir"
fi

seg_dir_args=(--seg-dir "$seg_dir")

# ---------------------------------------------------------------------
# Pipeline helper
# ---------------------------------------------------------------------

run_stage() {
  local label="$1"
  shift

  log "============================================================"
  log "START: $label"

  "$@"

  log "DONE:  $label"
  log "============================================================"
}

# ---------------------------------------------------------------------
# Start pipeline
# ---------------------------------------------------------------------

cd "$NNUNET_ROOT"

log "Using Python: $python_cmd"
log "nnU-Net root: $NNUNET_ROOT"
log "Prediction script: $prediction_script"
log "Prediction input: $prediction_input_dir"
log "Prediction device: $prediction_device"
log "Prediction output: $prediction_output_dir"
log "Discovered subjects: ${#discovered_subjects[@]}"
log "Selected subjects: ${#selected_subjects[@]} -> ${selected_subjects[*]}"
log "Tumor segmentation directory: $seg_dir"

# ---------------------------------------------------------------------
# STAGE 1: Four-model prediction and ensemble
# ---------------------------------------------------------------------

# log "Preparing prediction output directory..."
# mkdir -p "$prediction_output_dir"

# # Remove previous ensemble outputs for the selected subjects.
# # This prevents an old ensemble from being mistaken for a new result.
# for s in "${selected_subjects[@]}"; do
#   rm -f "$prediction_output_dir/$s.nii.gz"
#   rm -rf "$prediction_output_dir/ensemble_details/$s"
# done

# prediction_cmd=(
#   "$python_cmd"
#   "$prediction_script"
#   --input "$prediction_input_dir"
#   --subjects "${selected_subjects[@]}"
#   --device "$prediction_device"
# )

# # Deliberately do NOT pass --validate.
# run_stage "01_four_model_prediction_and_ensemble" "${prediction_cmd[@]}"

# # Verify that every selected subject has a newly generated ensemble.
# for s in "${selected_subjects[@]}"; do
#   ensemble_file="$prediction_output_dir/$s.nii.gz"

#   if [[ ! -s "$ensemble_file" ]]; then
#     echo "ERROR: Ensemble file missing or empty:"
#     echo "  $ensemble_file"
#     exit 1
#   fi

#   log "Verified ensemble: $ensemble_file"
# done

# # If the user explicitly provided another segmentation directory,
# # downstream scripts use that directory instead of the ensemble.
# if [[ "$seg_dir_explicit" == true ]]; then
#   log "Using user-specified segmentation directory: $seg_dir"
# else
#   log "Using generated four-model ensemble: $seg_dir"
# fi

# ---------------------------------------------------------------------
# STAGE 2: SynthSeg
# ---------------------------------------------------------------------

run_stage "02_05_run_synthseg" \
  "$python_cmd" "$SCRIPT_DIR/05_run_synthseg.py" \
  "${selection_args[@]}"

# ---------------------------------------------------------------------
# STAGE 3: Validate SynthSeg
# ---------------------------------------------------------------------

run_stage "03_05_validate_synthseg" \
  "$python_cmd" "$SCRIPT_DIR/05_validate_synthseg.py" \
  "${selection_args[@]}" \
  "${seg_dir_args[@]}"

# ---------------------------------------------------------------------
# STAGE 4: Tumor anatomical overlap
# ---------------------------------------------------------------------

run_stage "04_07_tumor_anatomical_overlap" \
  "$python_cmd" "$SCRIPT_DIR/07_tumor_anatomical_overlap.py" \
  "${selection_args[@]}" \
  "${seg_dir_args[@]}"

# ---------------------------------------------------------------------
# STAGE 5: Combined tumor anatomy visualization
# ---------------------------------------------------------------------

run_stage "05_08_combined_tumor_anatomy_visualization" \
  "$python_cmd" "$SCRIPT_DIR/08_combined_tumor_anatomy_visualization.py" \
  "${selection_args[@]}" \
  "${seg_dir_args[@]}"

# ---------------------------------------------------------------------
# STAGE 6: Prepare MRI and segmentation inputs
# ---------------------------------------------------------------------

run_stage "06_09_prepare_mri_and_segmentation_inputs" \
  "$python_cmd" "$SCRIPT_DIR/09_prepare_mri_and_segmentation_inputs.py" \
  "${selection_args[@]}" \
  "${seg_dir_args[@]}"

# ---------------------------------------------------------------------
# STAGE 7: Prepare case data
# ---------------------------------------------------------------------

run_stage "07_10_prepare_case_data" \
  "$python_cmd" "$SCRIPT_DIR/10_prepare_case_data.py" \
  "${selection_args[@]}"



# ---------------------------------------------------------------------
# STAGE 8: Gemini report generation
# ---------------------------------------------------------------------

if [[ "$skip_gemini" == true ]]; then
  log "Skipping Gemini stage by request (--skip-gemini)."
  log "All preceding pipeline stages completed successfully."
  exit 0
fi

for s in "${selected_subjects[@]}"; do

  gemini_cmd=(
    "$python_cmd"
    "$SCRIPT_DIR/11_generate_gemini_report.py"
    --subject "$s"
    --stage "$gemini_stage"
  )

  if [[ "$gemini_dry_run" == true ]]; then
    gemini_cmd+=(--dry-run)
  fi

  run_stage "08_11_generate_gemini_report [$s]" "${gemini_cmd[@]}"

done

# ---------------------------------------------------------------------
# Finished
# ---------------------------------------------------------------------

log "============================================================"
log "PIPELINE FINISHED SUCCESSFULLY"
log "Subjects processed: ${selected_subjects[*]}"
log "Ensemble directory: $prediction_output_dir"
log "Tumor segmentation directory used downstream: $seg_dir"
log "============================================================"
