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
                                (default: nnUNet_raw/Dataset202_BraTS/imagesTr)
  --prediction-device DEVICE    cuda or cpu (default: cuda)
  --seg-dir PATH                Override tumour segmentation directory
                                (default: prediction ensemble if every selected
                                subject mask exists, otherwise labelsTr)
  --gemini-only                 Skip SynthSeg/overlap/MRI prep; stage case data
                                and generate the Gemini report for each subject
  --gemini-stage STAGE          all, images, report, or select (default: all)
                                select rebuilds {subject}.md from the existing
                                synthesized report using 04_report_selection.md
  --gemini-image-set SET        auto, full, or fast (default: auto)
                                auto starts with fast images, corrects checker
                                warnings, and falls back to full if needed
                                full uploads the staged 35-37 images
                                fast uploads about 9-10 high-yield images
  --gemini-force                Pass --force so Gemini regenerates existing reports
  --gemini-dry-run              Pass --dry-run to Gemini
  --skip-gemini                 Skip Gemini report generation
  --short-only                  Write concise all-section {subject}_concise.md/.pdf
                                from existing named reports; does not call Gemini
  --concise-only                Same as --short-only
  -h, --help                    Show this help

Pipeline order:
  1) predict_configured_models.py   (currently commented out)
  2) 05_run_synthseg.py
  3) 05_validate_synthseg.py
  4) 07_tumor_anatomical_overlap.py
  5) 08_combined_tumor_anatomy_visualization.py
  6) 09_prepare_mri_and_segmentation_inputs.py
  7) 10_prepare_case_data.py
  8) 11_generate_gemini_report.py   (independently per subject)
       --stage all writes:
         {subject}_interpretation.md
         {subject}_report.md
         {subject}.md   (selected sections from 04_report_selection.md)
  9) 19_write_concise_report.py     ({subject}_concise.md and {subject}_concise.pdf,
                                    all sections, concise Findings)

Examples:
  ./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
      --subject BraTSPED_00010

  ./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
      --subject BraTSPED_00005 --gemini-only --gemini-force

  ./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
      --subject BraTSPED_00017 --gemini-only

  ./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
      --subject BraTSPED_00017 --gemini-stage select

  ./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
      --subject BraTSPED_00005 --gemini-only --gemini-image-set fast

  ./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
      --subjects BraTSPED_00003 BraTSPED_00005 BraTSPED_00010 \
      --gemini-dry-run

  ./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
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
gemini_image_set="auto"
gemini_dry_run=false
gemini_force=false
gemini_only=false
skip_gemini=false
short_only=false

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

    --gemini-image-set)
      [[ $# -ge 2 ]] || { echo "Missing value for --gemini-image-set"; exit 1; }
      gemini_image_set="$2"
      shift 2
      ;;

    --gemini-force)
      gemini_force=true
      shift
      ;;

    --gemini-only)
      gemini_only=true
      shift
      ;;

    --gemini-dry-run)
      gemini_dry_run=true
      shift
      ;;

    --skip-gemini)
      skip_gemini=true
      shift
      ;;

    --short-only|--concise-only)
      short_only=true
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

if [[ "$gemini_only" == true && "$skip_gemini" == true ]]; then
  echo "ERROR: --gemini-only cannot be combined with --skip-gemini"
  exit 1
fi

if [[ "$short_only" == true && "$skip_gemini" == true ]]; then
  echo "ERROR: --short-only cannot be combined with --skip-gemini"
  exit 1
fi

case "$gemini_stage" in
  all|images|report|select) ;;
  *)
    echo "Invalid --gemini-stage: $gemini_stage"
    echo "Use one of: all, images, report, select"
    exit 1
    ;;
esac

case "$gemini_image_set" in
  auto|full|fast) ;;
  *)
    echo "Invalid --gemini-image-set: $gemini_image_set"
    echo "Use one of: auto, full, fast"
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
labels_dir="$NNUNET_ROOT/nnUNet_raw/Dataset202_BraTS/labelsTr"
image_dir="$NNUNET_ROOT/nnUNet_raw/Dataset202_BraTS/imagesTr"
gemini_root="$NNUNET_ROOT/brain_tumor_reporting/reporting/gemini"
gemini_env="$gemini_root/.env"

if [[ -z "$prediction_input_dir" ]]; then
  prediction_input_dir="$image_dir"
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

# Always pass explicit subject IDs downstream. Several stage scripts do not
# accept --limit, and --all is not interpreted the same way by every script.
selection_args=()

if [[ ${#selected_subjects[@]} -eq 1 ]]; then
  selection_args=(--subject "${selected_subjects[0]}")
else
  selection_args=(--subjects "${selected_subjects[@]}")
fi

# ---------------------------------------------------------------------
# Configure segmentation directory
# ---------------------------------------------------------------------

subject_mask_exists() {
  local directory="$1"
  local subject_id="$2"
  [[ -f "$directory/$subject_id.nii.gz" || -f "$directory/$subject_id.nii" ]]
}

all_selected_masks_exist() {
  local directory="$1"
  local subject_id

  [[ -d "$directory" ]] || return 1

  for subject_id in "${selected_subjects[@]}"; do
    if ! subject_mask_exists "$directory" "$subject_id"; then
      return 1
    fi
  done

  return 0
}

if [[ "$gemini_only" != true && "$gemini_stage" != "select" ]]; then
  if [[ "$seg_dir_explicit" == true ]]; then
    if [[ ! -d "$seg_dir" ]]; then
      echo "Segmentation directory override not found: $seg_dir"
      exit 1
    fi
  elif all_selected_masks_exist "$prediction_output_dir"; then
    seg_dir="$prediction_output_dir"
  elif all_selected_masks_exist "$labels_dir"; then
    seg_dir="$labels_dir"
  else
    echo "ERROR: No complete tumour segmentation directory found for:"
    echo "  ${selected_subjects[*]}"
    echo "Checked:"
    echo "  $prediction_output_dir"
    echo "  $labels_dir"
    echo "Pass --seg-dir PATH if the masks are stored elsewhere."
    exit 1
  fi

  for s in "${selected_subjects[@]}"; do
    if ! subject_mask_exists "$seg_dir" "$s"; then
      echo "ERROR: Tumour mask not found for $s in $seg_dir"
      exit 1
    fi
  done

  seg_dir_args=(--seg-dir "$seg_dir")
else
  seg_dir_args=()
fi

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

require_gemini_inputs() {
  local subject_id="$1"
  local case_dir="$gemini_root/$subject_id"
  local missing=0
  local required=()

  if [[ "$gemini_stage" == "select" ]]; then
    required=("$case_dir/generated/${subject_id}_report.md")
  else
    required=(
      "$case_dir/prepared/case_summary.json"
      "$case_dir/prepared/gemini_selected_images.json"
    )
  fi

  for path in "${required[@]}"; do
    if [[ ! -f "$path" ]]; then
      echo "ERROR: Missing Gemini input for $subject_id:"
      echo "  $path"
      missing=1
    fi
  done

  if [[ "$missing" -ne 0 ]]; then
    if [[ "$gemini_stage" == "select" ]]; then
      echo "Generate the synthesized report first with --gemini-only or --gemini-stage report."
    else
      echo "Run the preparation stages first, or omit --gemini-only."
    fi
    exit 1
  fi
}

verify_gemini_outputs() {
  local subject_id="$1"
  local generated_dir="$gemini_root/$subject_id/generated"
  local missing=0
  local required=()

  if [[ "$gemini_dry_run" == true ]]; then
    return 0
  fi

  case "$gemini_stage" in
    images)
      required=("$generated_dir/${subject_id}_interpretation.md")
      ;;
    report|select)
      required=(
        "$generated_dir/${subject_id}_report.md"
        "$generated_dir/${subject_id}.md"
      )
      ;;
    all)
      required=(
        "$generated_dir/${subject_id}_interpretation.md"
        "$generated_dir/${subject_id}_report.md"
        "$generated_dir/${subject_id}.md"
      )
      ;;
  esac

  for path in "${required[@]}"; do
    if [[ ! -s "$path" ]]; then
      echo "ERROR: Gemini output missing or empty:"
      echo "  $path"
      missing=1
    else
      log "Verified Gemini output: $path"
    fi
  done

  if [[ "$missing" -ne 0 ]]; then
    exit 1
  fi
}

clean_generated_extras() {
  local subject_id="$1"
  local generated_dir="$gemini_root/$subject_id/generated"
  local path

  [[ -d "$generated_dir" ]] || return 0

  shopt -s nullglob
  for path in "$generated_dir"/*; do
    case "$(basename "$path")" in
      "${subject_id}_interpretation.md"|"${subject_id}_report.md"|"${subject_id}.md"|"${subject_id}_concise.md"|"${subject_id}_concise.pdf"|upload_ready)
        ;;
      *)
        rm -rf "$path"
        ;;
    esac
  done
  shopt -u nullglob
}

verify_concise_report() {
  local subject_id="$1"
  local named_path="$gemini_root/$subject_id/generated/${subject_id}.md"
  local md_path="$gemini_root/$subject_id/generated/${subject_id}_concise.md"
  local pdf_path="$gemini_root/$subject_id/generated/${subject_id}_concise.pdf"
  local shared_pdf="$NNUNET_ROOT/brain_tumor_reporting/reporting/report_figures/${subject_id}_concise.pdf"

  if [[ ! -s "$named_path" ]]; then
    echo "ERROR: Named report missing after concise-report generation:"
    echo "  $named_path"
    exit 1
  fi
  if [[ ! -s "$md_path" ]]; then
    echo "ERROR: Concise report markdown missing or empty:"
    echo "  $md_path"
    exit 1
  fi
  if [[ ! -s "$pdf_path" ]]; then
    echo "ERROR: Concise report PDF missing or empty:"
    echo "  $pdf_path"
    exit 1
  fi
  if [[ ! -s "$shared_pdf" ]]; then
    echo "ERROR: Shared concise report PDF missing or empty:"
    echo "  $shared_pdf"
    exit 1
  fi
  log "Verified concise report PDF: $pdf_path"
  "$python_cmd" "$SCRIPT_DIR/19_write_concise_report.py" --check --subject "$subject_id"
  log "Verified concise report wording: $md_path"
}

# ---------------------------------------------------------------------
# Start pipeline
# ---------------------------------------------------------------------

cd "$NNUNET_ROOT"

log "Using Python: $python_cmd"
log "nnU-Net root: $NNUNET_ROOT"
log "Discovered subjects: ${#discovered_subjects[@]}"
log "Selected subjects: ${#selected_subjects[@]} -> ${selected_subjects[*]}"
log "Gemini only: $gemini_only"
log "Gemini stage: $gemini_stage"
log "Gemini image set: $gemini_image_set"
log "Gemini force: $gemini_force"
log "Gemini dry-run: $gemini_dry_run"
log "Short findings only: $short_only"

if [[ "$short_only" == true ]]; then
  for s in "${selected_subjects[@]}"; do
    named_report="$gemini_root/$s/generated/${s}.md"
    if [[ ! -s "$named_report" ]]; then
      echo "ERROR: Named report not found for short Findings:"
      echo "  $named_report"
      exit 1
    fi
  done

  run_stage "09_19_write_concise_report" \
    "$python_cmd" "$SCRIPT_DIR/19_write_concise_report.py" \
    "${selection_args[@]}"

  for s in "${selected_subjects[@]}"; do
    verify_concise_report "$s"
    clean_generated_extras "$s"
  done

  log "============================================================"
  log "CONCISE REPORT FINISHED SUCCESSFULLY"
  log "Subjects processed: ${selected_subjects[*]}"
  log "Concise report: $gemini_root/<subject>/generated/<subject>_concise.pdf"
  log "============================================================"
  exit 0
fi

if [[ "$gemini_only" != true && "$gemini_stage" != "select" ]]; then
  log "Tumour segmentation directory: $seg_dir"
fi

# ---------------------------------------------------------------------
# STAGE 1: Four-model prediction and ensemble
# ---------------------------------------------------------------------

# Prediction remains optional/commented. Downstream stages use --seg-dir.

# ---------------------------------------------------------------------
# Preparation stages
# ---------------------------------------------------------------------

if [[ "$gemini_stage" == "select" ]]; then
  log "Skipping preparation stages; rebuilding the named selected report only."
elif [[ "$gemini_only" == true ]]; then
  log "Skipping SynthSeg, overlap, visualization, and MRI-prep stages (--gemini-only)."
else
  run_stage "02_05_run_synthseg" \
    "$python_cmd" "$SCRIPT_DIR/05_run_synthseg.py" \
    "${selection_args[@]}"

  run_stage "03_05_validate_synthseg" \
    "$python_cmd" "$SCRIPT_DIR/05_validate_synthseg.py" \
    "${selection_args[@]}" \
    "${seg_dir_args[@]}"

  run_stage "04_07_tumor_anatomical_overlap" \
    "$python_cmd" "$SCRIPT_DIR/07_tumor_anatomical_overlap.py" \
    "${selection_args[@]}" \
    "${seg_dir_args[@]}"

  run_stage "05_08_combined_tumor_anatomy_visualization" \
    "$python_cmd" "$SCRIPT_DIR/08_combined_tumor_anatomy_visualization.py" \
    "${selection_args[@]}" \
    "${seg_dir_args[@]}"

  run_stage "06_09_prepare_mri_and_segmentation_inputs" \
    "$python_cmd" "$SCRIPT_DIR/09_prepare_mri_and_segmentation_inputs.py" \
    "${selection_args[@]}" \
    "${seg_dir_args[@]}"
fi

# Case-data staging is required before Gemini, including independent runs.
if [[ "$gemini_stage" != "select" ]]; then
  run_stage "07_10_prepare_case_data" \
    "$python_cmd" "$SCRIPT_DIR/10_prepare_case_data.py" \
    "${selection_args[@]}"
fi

# ---------------------------------------------------------------------
# STAGE 8: Gemini report generation, independently per subject
# ---------------------------------------------------------------------

if [[ "$skip_gemini" == true ]]; then
  log "Skipping Gemini stage by request (--skip-gemini)."
  concise_subjects=()
  for s in "${selected_subjects[@]}"; do
    if [[ -s "$gemini_root/$s/generated/${s}.md" ]]; then
      concise_subjects+=("$s")
    else
      log "Skipping concise report for $s; named report is not present."
    fi
  done
  if [[ ${#concise_subjects[@]} -gt 0 ]]; then
    if [[ ${#concise_subjects[@]} -eq 1 ]]; then
      concise_args=(--subject "${concise_subjects[0]}")
    else
      concise_args=(--subjects "${concise_subjects[@]}")
    fi
    run_stage "09_19_write_concise_report" \
      "$python_cmd" "$SCRIPT_DIR/19_write_concise_report.py" \
      "${concise_args[@]}"
    for s in "${concise_subjects[@]}"; do
      verify_concise_report "$s"
      clean_generated_extras "$s"
    done
  fi
  log "All preceding pipeline stages completed successfully."
  exit 0
fi

if [[ "$gemini_dry_run" != true && "$gemini_stage" != "select" ]]; then
  if [[ ! -f "$gemini_env" ]]; then
    echo "ERROR: Gemini environment file not found:"
    echo "  $gemini_env"
    exit 1
  fi
fi

for s in "${selected_subjects[@]}"; do
  require_gemini_inputs "$s"

  gemini_cmd=(
    "$python_cmd"
    "$SCRIPT_DIR/11_generate_gemini_report.py"
    --subject "$s"
    --stage "$gemini_stage"
    --image-set "$gemini_image_set"
  )

  if [[ "$gemini_dry_run" == true ]]; then
    gemini_cmd+=(--dry-run)
  fi

  if [[ "$gemini_force" == true ]]; then
    gemini_cmd+=(--force)
  fi

  run_stage "08_11_generate_gemini_report [$s]" "${gemini_cmd[@]}"
  verify_gemini_outputs "$s"
done

# ---------------------------------------------------------------------
# STAGE 9: Concise all-section report from the named report
# ---------------------------------------------------------------------

if [[ "$gemini_dry_run" == true ]]; then
  log "Skipping concise-report generation after Gemini dry-run."
elif [[ "$gemini_stage" == "images" ]]; then
  log "Skipping concise-report generation; --gemini-stage images does not write a named report."
else
  run_stage "09_19_write_concise_report" \
    "$python_cmd" "$SCRIPT_DIR/19_write_concise_report.py" \
    "${selection_args[@]}"

  for s in "${selected_subjects[@]}"; do
    verify_concise_report "$s"
    clean_generated_extras "$s"
  done
fi

# ---------------------------------------------------------------------
# Finished
# ---------------------------------------------------------------------

log "============================================================"
log "PIPELINE FINISHED SUCCESSFULLY"
log "Subjects processed: ${selected_subjects[*]}"
if [[ "$gemini_only" != true && "$gemini_stage" != "select" ]]; then
  log "Tumour segmentation directory used downstream: $seg_dir"
fi
log "Gemini reports: $gemini_root/<subject>/generated/"
log "Named selected report: $gemini_root/<subject>/generated/<subject>.md"
if [[ "$gemini_dry_run" != true && "$gemini_stage" != "images" ]]; then
  log "Concise report PDF: $gemini_root/<subject>/generated/<subject>_concise.pdf"
fi
log "============================================================"
