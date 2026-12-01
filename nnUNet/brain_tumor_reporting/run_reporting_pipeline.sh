#!/usr/bin/env bash
set -Eeuo pipefail

usage() {
  cat <<'EOF'
Usage:
  run_reporting_pipeline.sh [SELECTION] [OPTIONS]

Selection (choose exactly one):
  --subject ID                  Run one subject (e.g. BraTSPED_00010)
  --subjects ID1 ID2 ...        Run multiple explicit subjects
  --limit N                     Run first N discovered subjects
  --all                         Run all discovered subjects

Options:
  --python PATH                 Python executable to use
  --seg-dir PATH                Segmentation directory (default: labelsTr_all)
  --gemini-stage STAGE          Stage for 11_generate_gemini_report.py
                                One of: all, images, report (default: all)
  --gemini-dry-run              Pass --dry-run to 11_generate_gemini_report.py
  --skip-gemini                 Run stages 05..10 only (skip stage 11)
  -h, --help                    Show this help

Pipeline order:
  1) 05_run_synthseg.py
  2) 05_validate_synthseg.py
  3) 07_tumor_anatomical_overlap.py
  4) 08_combined_tumor_anatomy_visualization.py
  5) 09_prepare_mri_and_segmentation_inputs.py
  6) 10_prepare_case_data.py
  7) 11_generate_gemini_report.py (per subject)

Examples:
  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh --subject BraTSPED_00010
  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh --subjects BraTSPED_00010 BraTSPED_00017
  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh --subjects BraTSPED_00010 BraTSPED_00017 --gemini-dry-run
  ./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh --limit 5 --skip-gemini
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

subject=""
limit=""
all=false
subjects=()
python_cmd=""
seg_dir=""
gemini_stage="all"
gemini_dry_run=false
skip_gemini=false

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
    --seg-dir)
      [[ $# -ge 2 ]] || { echo "Missing value for --seg-dir"; exit 1; }
      seg_dir="$2"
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

selection_count=0
[[ -n "$subject" ]] && ((selection_count+=1))
[[ ${#subjects[@]} -gt 0 ]] && ((selection_count+=1))
[[ -n "$limit" ]] && ((selection_count+=1))
[[ "$all" == true ]] && ((selection_count+=1))

if [[ "$selection_count" -ne 1 ]]; then
  echo "Choose exactly one selection mode: --subject | --subjects | --limit | --all"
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

if [[ -z "$python_cmd" ]]; then
  if [[ -x "$NNUNET_ROOT/.venv/bin/python" ]]; then
    python_cmd="$NNUNET_ROOT/.venv/bin/python"
  elif [[ -x "$PROJECT_ROOT/.venv/bin/python" ]]; then
    python_cmd="$PROJECT_ROOT/.venv/bin/python"
  else
    python_cmd="python3"
  fi
fi

if ! command -v "$python_cmd" >/dev/null 2>&1; then
  echo "Python executable not found: $python_cmd"
  exit 1
fi

if [[ -n "$seg_dir" ]]; then
  if [[ ! -d "$seg_dir" ]]; then
    echo "Segmentation directory not found: $seg_dir"
    exit 1
  fi
fi

seg_dir_args=()
if [[ -n "$seg_dir" ]]; then
  seg_dir_args=(--seg-dir "$seg_dir")
fi

image_dir="$NNUNET_ROOT/nnUNet_raw/Dataset202_BraTS/imagesTr_all"
if [[ ! -d "$image_dir" ]]; then
  echo "Cannot find images directory: $image_dir"
  exit 1
fi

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

# de-duplicate while preserving order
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

for s in "${selected_subjects[@]}"; do
  if ! contains_subject "$s"; then
    echo "Subject not found in imagesTr_all: $s"
    exit 1
  fi
done

selection_args=()
if [[ -n "$subject" ]]; then
  selection_args=(--subject "$subject")
elif [[ ${#subjects[@]} -gt 0 ]]; then
  selection_args=(--subjects "${subjects[@]}")
elif [[ -n "$limit" ]]; then
  selection_args=(--limit "$limit")
else
  selection_args=(--all)
fi

run_stage() {
  local label="$1"
  shift
  log "START ${label}"
  "$@"
  log "DONE  ${label}"
}

cd "$NNUNET_ROOT"

log "Using Python: $python_cmd"
log "Discovered subjects: ${#discovered_subjects[@]}"
log "Selected subjects: ${#selected_subjects[@]} -> ${selected_subjects[*]}"
if [[ -n "$seg_dir" ]]; then
  log "Segmentation directory override: $seg_dir"
fi

run_stage "05_run_synthseg" \
  "$python_cmd" "$SCRIPT_DIR/05_run_synthseg.py" "${selection_args[@]}"

run_stage "05_validate_synthseg" \
  "$python_cmd" "$SCRIPT_DIR/05_validate_synthseg.py" "${selection_args[@]}" \
  "${seg_dir_args[@]}"

run_stage "07_tumor_anatomical_overlap" \
  "$python_cmd" "$SCRIPT_DIR/07_tumor_anatomical_overlap.py" "${selection_args[@]}" \
  "${seg_dir_args[@]}"

run_stage "08_combined_tumor_anatomy_visualization" \
  "$python_cmd" "$SCRIPT_DIR/08_combined_tumor_anatomy_visualization.py" "${selection_args[@]}" \
  "${seg_dir_args[@]}"

run_stage "09_prepare_mri_and_segmentation_inputs" \
  "$python_cmd" "$SCRIPT_DIR/09_prepare_mri_and_segmentation_inputs.py" "${selection_args[@]}" \
  "${seg_dir_args[@]}"

run_stage "10_prepare_case_data" \
  "$python_cmd" "$SCRIPT_DIR/10_prepare_case_data.py" "${selection_args[@]}"

if [[ "$skip_gemini" == true ]]; then
  log "Skipping Gemini stage by request (--skip-gemini)."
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

  run_stage "11_generate_gemini_report [$s]" "${gemini_cmd[@]}"
done

log "Pipeline finished successfully."
