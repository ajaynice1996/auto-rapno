
#!/usr/bin/env python3

"""
Prepare structured case data and image inventory for Gemini.

Features:
    --subject SUBJECT
    --subjects S1 S2 ...
    --all

Automatically stages available inputs:
    - Tumor anatomical overlap JSON/CSV
    - Top affected regions JSON/CSV
    - SynthSeg QC CSV (optional)
    - SynthSeg validation report (optional)
    - Tumor volumes CSV (optional)
    - Combined tumor anatomy visualization (optional)

Generates:
    prepared/case_summary.json
    prepared/image_manifest.json
    prepared/gemini_selected_images.json

Missing optional QC and validation files do not cause failure.
"""

import argparse
import csv
import json
import re
import shutil
import sys
from pathlib import Path

import nibabel as nib
import numpy as np
from scipy import ndimage

print("\n\n\n\nPreparing structured case data for Gemini...-----------------------\n\n\n\n")

SCRIPT_DIR = Path(__file__).resolve().parent

# Project structure:
# auto-rapno/
# └── nnUNet/
#     ├── nnunet_autorapno/
#     │   └── 10_prepare_case_data.py
#     └── brain_tumor_reporting/
#         ├── outputs/
#         └── reporting/gemini/

NNUNET_ROOT = SCRIPT_DIR.parent
PROJECT_ROOT = NNUNET_ROOT.parent

REPORTING_ROOT = NNUNET_ROOT / "brain_tumor_reporting"
GEMINI_ROOT = REPORTING_ROOT / "reporting" / "gemini"

MRI_DIR = (
    NNUNET_ROOT
    / "nnUNet_raw"
    / "Dataset202_BraTS"
    / "imagesTr"
)

OVERLAP_ROOT = (
    REPORTING_ROOT
    / "outputs"
    / "tumor_anatomical_overlap"
)

SYNTHSEG_ROOT = (
    REPORTING_ROOT
    / "outputs"
    / "synthseg"
)

VISUALIZATION_ROOT = (
    REPORTING_ROOT
    / "outputs"
    / "visualization"
)

OUTPUT_ROOT = REPORTING_ROOT / "outputs"



# ---------------------------------------------------------
# Basic utilities
# ---------------------------------------------------------

def load_json(path):
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_text(path):
    return path.read_text(encoding="utf-8", errors="replace")


def find_tumor_mask(subject, overlap_data):
    candidates = []
    input_files = (overlap_data or {}).get("input_files") or {}
    recorded = input_files.get("tumor_segmentation")
    if recorded:
        candidates.append(Path(recorded))
    candidates.extend(
        [
            NNUNET_ROOT / "nnUNet_raw" / "Dataset202_BraTS" / "labelsTr" / f"{subject}.nii.gz",
            NNUNET_ROOT / "nnUNet_results" / "prediction" / f"{subject}.nii.gz",
        ]
    )
    for path in candidates:
        if path.is_file():
            return path
    return None


def measure_whole_tumor_dimensions(mask_path):
    image = nib.load(str(mask_path))
    data = np.asanyarray(image.dataobj)
    whole_tumor = np.isin(data, (1, 2, 3, 4))
    if not np.any(whole_tumor):
        return None

    labeled, component_count = ndimage.label(
        whole_tumor, structure=np.ones((3, 3, 3), dtype=int)
    )
    if component_count > 1:
        counts = np.bincount(labeled.ravel())
        counts[0] = 0
        whole_tumor = labeled == int(counts.argmax())

    coords = np.argwhere(whole_tumor)
    spacing = [float(value) for value in image.header.get_zooms()[:3]]
    axcodes = nib.aff2axcodes(image.affine)
    extents_mm = {}
    voxel_extents = {}
    for axis, code in enumerate(axcodes):
        voxel_extent = int(coords[:, axis].max() - coords[:, axis].min() + 1)
        extent_mm = round(voxel_extent * spacing[axis], 1)
        voxel_extents[code] = voxel_extent
        if code in {"L", "R"}:
            extents_mm["left_right_mm"] = extent_mm
        elif code in {"A", "P"}:
            extents_mm["anterior_posterior_mm"] = extent_mm
        elif code in {"S", "I"}:
            extents_mm["superior_inferior_mm"] = extent_mm

    length_mm = extents_mm.get("superior_inferior_mm")
    width_mm = extents_mm.get("left_right_mm")
    depth_mm = extents_mm.get("anterior_posterior_mm")
    if None in (length_mm, width_mm, depth_mm):
        return None

    return {
        "method": (
            "Axis-aligned bounding box of the largest connected "
            "whole-tumor component, labels 1-4, on the segmentation grid."
        ),
        "connected_components": int(component_count),
        "mask_path": str(mask_path),
        "voxel_spacing_mm": spacing,
        "orientation": list(axcodes),
        "voxel_extents": voxel_extents,
        "length_mm": length_mm,
        "width_mm": width_mm,
        "depth_mm": depth_mm,
        "length_cm": round(length_mm / 10.0, 2),
        "width_cm": round(width_mm / 10.0, 2),
        "depth_cm": round(depth_mm / 10.0, 2),
        "left_right_mm": width_mm,
        "anterior_posterior_mm": depth_mm,
        "superior_inferior_mm": length_mm,
        "l_w_d_mm": f"{length_mm:.1f} x {width_mm:.1f} x {depth_mm:.1f} mm",
        "l_w_d_cm": (
            f"{length_mm / 10.0:.2f} x {width_mm / 10.0:.2f} x "
            f"{depth_mm / 10.0:.2f} cm"
        ),
        "axis_definition": {
            "L": "superior-inferior / craniocaudal length",
            "W": "left-right width",
            "D": "anterior-posterior depth",
        },
        "report_line": (
            f"Whole tumor (WT) size: {length_mm:.1f} x {width_mm:.1f} x "
            f"{depth_mm:.1f} mm ({length_mm / 10.0:.2f} x "
            f"{width_mm / 10.0:.2f} x {depth_mm / 10.0:.2f} cm) "
            "(L x W x D). L is superior-inferior, W is left-right, "
            "and D is anterior-posterior."
        ),
        "note": (
            "L is superior-inferior, W is left-right, "
            "and D is anterior-posterior."
        ),
    }


def relative_to_case(path, case_dir):
    return str(path.relative_to(case_dir))


def find_image(case_dir, filename):
    matches = sorted(case_dir.rglob(filename))
    return matches[0] if matches else None


def make_image_entry(path, case_dir, category, reason, **details):
    return {
        "path": relative_to_case(path, case_dir),
        "category": category,
        "reason_for_selection": reason,
        **details,
    }


def expected_original_mri_files(subject, original_dir):
    sequences = ("T1n", "T1c", "T2f", "T2w")
    planes = ("axial", "coronal", "sagittal")
    paths = []

    for sequence in sequences:
        sequence_dir = original_dir / sequence
        for plane in planes:
            paths.append(
                sequence_dir / f"{subject}_{sequence}_{plane}_collage.png"
            )
        paths.append(
            sequence_dir / f"{subject}_{sequence}_multiplanar_3x3.png"
        )

    paths.append(
        original_dir / f"{subject}_matched_axial_comparison_v3.png"
    )
    return paths


def compact_alignment_metadata(alignment_metadata):
    data = None

    for folder_data in (alignment_metadata or {}).values():
        if isinstance(folder_data, dict) and isinstance(
            folder_data.get("data"), dict
        ):
            data = folder_data["data"]
            break
        if isinstance(folder_data, dict) and "tumour_laterality" in folder_data:
            data = folder_data
            break

    if not data:
        return {}

    return {
        "canonical_orientation": data.get("canonical_orientation"),
        "native_orientation": data.get("native_orientation"),
        "display_orientation": data.get("display_orientation"),
        "tumour_laterality": data.get("tumour_laterality"),
        "selected_slice_indices": data.get("selected_slice_indices"),
        "multiplanar_slice_indices": data.get(
            "multiplanar_slice_indices"
        ),
    }


def compact_reference_grid(reference_grid):
    grid = reference_grid or {}
    return {
        "shape": grid.get("shape"),
        "voxel_spacing_mm": grid.get("voxel_spacing_mm"),
        "orientation": grid.get("orientation"),
        "note": grid.get("note"),
    }


def compact_qc_summary(qc_summary):
    if not qc_summary:
        return None

    row = qc_summary.get("subject_row") or {}
    compact_row = {
        key: value
        for key, value in row.items()
        if key and value not in (None, "")
    }

    return {
        "scores": compact_row,
        "interpretation": qc_summary.get("interpretation"),
    }


def compact_validation_excerpt(validation_text, limit=500):
    if not validation_text:
        return None

    excerpt = " ".join(validation_text.split())
    if len(excerpt) > limit:
        return excerpt[:limit].rstrip() + "..."
    return excerpt


def subject_column(fieldnames):
    if not fieldnames:
        return None

    candidates = {
        "subject",
        "subject_id",
        "subjectid",
        "case",
        "case_id",
        "patient",
        "patient_id",
    }

    for name in fieldnames:
        if name.strip().lower() in candidates:
            return name

    return None


def subject_id_matches(value, subject):
    """Match BraTSPED_00005 and channel IDs such as BraTSPED_00005_0000."""

    text = str(value or "").strip()
    if not text:
        return False
    if text == subject:
        return True
    if text.startswith(subject + "_"):
        return True
    stem = Path(text).name
    if stem.endswith(".nii.gz"):
        stem = stem[:-7]
    elif stem.endswith(".nii"):
        stem = stem[:-4]
    return stem == subject or stem.startswith(subject + "_")


def apply_affine(affine, voxel_xyz):
    x, y, z = voxel_xyz
    return [
        affine[0][0] * x + affine[0][1] * y + affine[0][2] * z + affine[0][3],
        affine[1][0] * x + affine[1][1] * y + affine[1][2] * z + affine[1][3],
        affine[2][0] * x + affine[2][1] * y + affine[2][2] * z + affine[2][3],
    ]


def classify_offset(offset_mm, negative_label, positive_label, tolerance_mm=5.0):
    if offset_mm is None:
        return "indeterminate"
    if abs(offset_mm) < tolerance_mm:
        return "midline" if negative_label in {"left", "right"} else "central"
    return negative_label if offset_mm < 0 else positive_label


def build_location_laterality_block(overlap_data, alignment_laterality, top_overlaps):
    """
    Authoritative spatial summary for Gemini.

    Laterality uses the same world-coordinate rule as overlap/display:
    negative offset from the volume midline is patient left.
    Anterior/posterior and superior/inferior use the native orientation.
    """

    laterality = (
        overlap_data.get("tumor_laterality")
        or alignment_laterality
        or {}
    )
    grid = overlap_data.get("reference_grid") or {}
    affine = grid.get("affine")
    shape = grid.get("shape") or []
    orientation = [str(axis).upper() for axis in (grid.get("orientation") or [])]
    centroid_voxel = laterality.get("centroid_voxel_xyz")
    centroid_world = laterality.get("centroid_ras_mm")

    ap_offset = None
    si_offset = None
    ap_position = "indeterminate"
    si_position = "indeterminate"
    midline_world = None

    if (
        isinstance(affine, list)
        and len(affine) >= 3
        and isinstance(shape, list)
        and len(shape) >= 3
        and isinstance(centroid_voxel, list)
        and len(centroid_voxel) >= 3
    ):
        midline_voxel = [(float(dim) - 1.0) / 2.0 for dim in shape[:3]]
        midline_world = [
            round(value, 2)
            for value in apply_affine(affine, midline_voxel)
        ]
        if not (isinstance(centroid_world, list) and len(centroid_world) >= 3):
            centroid_world = apply_affine(affine, centroid_voxel)

        y_offset = float(centroid_world[1]) - float(midline_world[1])
        z_offset = float(centroid_world[2]) - float(midline_world[2])
        y_axis = orientation[1] if len(orientation) > 1 else "P"
        z_axis = orientation[2] if len(orientation) > 2 else "S"

        # Native +Y is posterior in LPS and anterior in RAS.
        if y_axis == "A":
            ap_offset = y_offset
            ap_position = classify_offset(ap_offset, "posterior", "anterior")
        else:
            ap_offset = -y_offset
            ap_position = classify_offset(ap_offset, "posterior", "anterior")

        if z_axis == "I":
            si_offset = -z_offset
        else:
            si_offset = z_offset
        si_position = classify_offset(si_offset, "inferior", "superior")

        ap_offset = round(ap_offset, 2)
        si_offset = round(si_offset, 2)

    wt_regions = []
    for row in (top_overlaps or {}).get("WT") or []:
        name = row.get("anatomy_label_name")
        if name:
            wt_regions.append({
                "anatomy_label_name": name,
                "overlap_volume_ml": row.get("overlap_volume_ml"),
                "percent_tumor_in_anatomy": row.get("percent_tumor_in_anatomy"),
            })

    hemisphere = overlap_data.get("wt_hemisphere_overlap") or {}
    mask_source = (
        (overlap_data.get("input_files") or {}).get("tumor_segmentation")
    )

    block = {
        "side": laterality.get("side"),
        "offset_from_midline_mm": laterality.get("offset_from_midline_mm"),
        "midline_world_x_mm": laterality.get("midline_ras_x_mm"),
        "centroid_voxel_xyz": laterality.get("centroid_voxel_xyz"),
        "centroid_world_mm": (
            [round(float(v), 2) for v in centroid_world]
            if isinstance(centroid_world, (list, tuple))
            else laterality.get("centroid_ras_mm")
        ),
        "midline_world_mm": midline_world,
        "anterior_posterior_offset_mm": ap_offset,
        "anterior_posterior_position": ap_position,
        "superior_inferior_offset_mm": si_offset,
        "superior_inferior_position": si_position,
        "wt_hemisphere_overlap_ml": {
            "left": hemisphere.get("left_ml"),
            "right": hemisphere.get("right_ml"),
            "non_lateralized": hemisphere.get("non_lateralized_ml"),
            "dominant_named_hemisphere": hemisphere.get(
                "dominant_named_hemisphere"
            ),
        },
        "top_wt_synthseg_regions": wt_regions[:5],
        "segmentation_source": mask_source,
        "display_rules": {
            "axial_coronal": (
                "Radiological display: marker R is patient right and "
                "appears on the viewer left."
            ),
            "sagittal": (
                "Marker A is anterior and appears on the displayed left."
            ),
            "laterality": (
                "Negative offset from the volume midline is patient left. "
                "Do not use the sign of a world X coordinate alone."
            ),
        },
        "instruction": (
            "Use this block as the authoritative left/right and "
            "anterior/posterior reference. Confirm it on the original MRI "
            "using the burned-in R/L/A/P markers. SynthSeg names such as "
            "ctx-lh-* are patient left. Copy volumes only from the "
            "structured case summary, not from overlay image headers."
        ),
    }
    return block


# ---------------------------------------------------------
# Subject discovery
# ---------------------------------------------------------

def discover_subjects():
    if not MRI_DIR.is_dir():
        raise FileNotFoundError(
            f"MRI directory not found: {MRI_DIR}"
        )

    subjects = set()

    for path in MRI_DIR.iterdir():
        if not path.is_file():
            continue

        match = re.match(
            r"^(BraTSPED_\d+)_0000\.nii(?:\.gz)?$",
            path.name,
            flags=re.IGNORECASE,
        )

        if match:
            subjects.add(match.group(1))

    return sorted(subjects)


# ---------------------------------------------------------
# Anatomical visualization staging
# ---------------------------------------------------------

def stage_anatomical_visualization(subject, anatomy_dir):
    """
    Copy the subject-specific combined anatomical visualization
    from outputs/visualization into the Gemini input directory.

    Example:
      Source:
        outputs/visualization/
        BraTSPED_00005_combined_tumor_anatomy.png

      Destination:
        reporting/gemini/BraTSPED_00005/llm_inputs/
        03_anatomical_visualizations/
    """

    filename = (
        f"{subject}_combined_tumor_anatomy.png"
    )

    source = VISUALIZATION_ROOT / filename

    anatomy_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    if not source.is_file():
        print(
            f"  WARNING: Combined anatomical visualization "
            f"not found for {subject}."
        )
        print(f"           Expected: {source}")
        return None

    destination = anatomy_dir / filename

    # Avoid copying a file onto itself.
    if source.resolve() != destination.resolve():
        shutil.copy2(source, destination)

    print(f"  Anatomical visualization: {source}")
    print(f"  Copied to:                {destination}")

    return destination


# ---------------------------------------------------------
# SynthSeg QC discovery (optional)
# ---------------------------------------------------------

def find_qc_source(subject):
    """
    Find a SynthSeg QC CSV.

    Supports:
      1. Subject-specific QC CSV.
      2. Combined QC CSV containing a subject column.

    Returns:
      (source_path, fields, filtered_rows)

    Returns (None, None, None) if no QC CSV is available.
    """

    if not SYNTHSEG_ROOT.exists():
        return None, None, None

    candidates = sorted(
        SYNTHSEG_ROOT.rglob("*.csv")
    )

    matches = []

    for path in candidates:
        if "qc" not in path.name.lower():
            continue

        try:
            with path.open(
                "r",
                encoding="utf-8-sig",
                newline="",
            ) as f:
                reader = csv.DictReader(f)
                fields = reader.fieldnames or []
                rows = list(reader)

            column = subject_column(fields)

            if column:
                matching = [
                    row for row in rows
                    if subject_id_matches(row.get(column, ""), subject)
                ]

                if matching:
                    matches.append(
                        (path, fields, matching)
                    )

            elif subject.lower() in path.name.lower():
                matches.append(
                    (path, fields, rows)
                )

        except (OSError, csv.Error):
            continue

    if not matches:
        return None, None, None

    subject_named = [
        item for item in matches
        if subject.lower() in item[0].name.lower()
    ]
    if subject_named:
        matches = subject_named

    if len(matches) > 1:
        raise RuntimeError(
            f"Multiple SynthSeg QC files match {subject}:\n"
            + "\n".join(str(item[0]) for item in matches)
        )

    return matches[0]


# ---------------------------------------------------------
# Validation report discovery (optional)
# ---------------------------------------------------------

def find_validation_source(subject):
    if not OUTPUT_ROOT.exists():
        return None

    matches = []

    for path in OUTPUT_ROOT.rglob("*.txt"):
        name = path.name.lower()

        if (
            subject.lower() in name
            and "validation" in name
        ):
            matches.append(path)

    if not matches:
        return None

    if len(matches) > 1:
        raise RuntimeError(
            f"Multiple validation reports match {subject}:\n"
            + "\n".join(str(p) for p in matches)
        )

    return matches[0]


# ---------------------------------------------------------
# Quantitative input staging
# ---------------------------------------------------------

def stage_quantitative_data(subject, quantitative_dir):
    """
    Copy available quantitative data.

    Required:
      - Anatomical overlap JSON
      - Top affected regions JSON
      - Anatomical overlap CSV

    Optional:
      - SynthSeg QC CSV
      - Validation report
      - Top affected regions CSV
      - Tumor volumes CSV

    Missing optional files do not cause failure.
    """

    quantitative_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    source_dir = OVERLAP_ROOT / subject

    required_overlap_files = [
        f"{subject}_tumor_anatomical_overlap.json",
        f"{subject}_top_affected_regions.json",
        f"{subject}_tumor_anatomical_overlap.csv",
    ]

    optional_overlap_files = [
        f"{subject}_top_affected_regions.csv",
    ]

    missing = []

    # Required anatomical overlap files
    for filename in required_overlap_files:
        source = source_dir / filename

        if source.is_file():
            shutil.copy2(
                source,
                quantitative_dir / filename,
            )
            print(f"  Quantitative input: {filename}")
        else:
            missing.append(str(source))

    # Optional top affected regions CSV
    for filename in optional_overlap_files:
        source = source_dir / filename

        if source.is_file():
            shutil.copy2(
                source,
                quantitative_dir / filename,
            )
            print(f"  Optional input: {filename}")

    # Optional SynthSeg QC
    qc_source, qc_fields, qc_rows = find_qc_source(subject)

    if qc_source is not None:
        qc_destination = (
            quantitative_dir / f"{subject}_qc.csv"
        )

        with qc_destination.open(
            "w",
            encoding="utf-8",
            newline="",
        ) as f:
            writer = csv.DictWriter(
                f,
                fieldnames=qc_fields,
            )
            writer.writeheader()
            writer.writerows(qc_rows)

        print(f"  SynthSeg QC copied: {qc_source}")

    else:
        print(
            f"  OPTIONAL: No SynthSeg QC CSV found for {subject}."
        )

    # Optional tumor volumes CSV
    volumes_candidates = []

    for root in (SYNTHSEG_ROOT, OUTPUT_ROOT):
        if root.exists():
            volumes_candidates.extend(
                root.rglob(f"{subject}*volumes*.csv")
            )

    volumes_candidates = sorted(set(volumes_candidates))

    if len(volumes_candidates) == 1:
        shutil.copy2(
            volumes_candidates[0],
            quantitative_dir / f"{subject}_volumes.csv",
        )
        print(
            f"  Tumor volumes copied: {volumes_candidates[0]}"
        )

    elif len(volumes_candidates) > 1:
        print(
            "  WARNING: Multiple volumes CSVs found; "
            "not selecting one automatically."
        )

    # Optional validation report
    validation_source = find_validation_source(subject)

    if validation_source is not None:
        shutil.copy2(
            validation_source,
            quantitative_dir
            / f"{subject}_validation_report.txt",
        )

        print(
            f"  Validation report copied: {validation_source}"
        )

    else:
        print(
            f"  OPTIONAL: No validation report found for {subject}."
        )

    return missing


# ---------------------------------------------------------
# Prepare one subject
# ---------------------------------------------------------

def prepare_subject(subject, copy_quantitative=True):
    print("\n" + "=" * 70)
    print(f"PREPARING SUBJECT: {subject}")
    print("=" * 70)

    case_dir = GEMINI_ROOT / subject

    input_dir = case_dir / "llm_inputs"
    prepared_dir = case_dir / "prepared"

    prepared_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    quantitative_dir = (
        input_dir / "04_quantitative_data"
    )

    original_dir = (
        input_dir / "01_original_mri"
    )

    segmentation_dir = (
        input_dir / "02_tumor_segmentation"
    )

    anatomy_dir = (
        input_dir / "03_anatomical_visualizations"
    )

    # -----------------------------------------------------
    # Stage available inputs
    # -----------------------------------------------------

    # Always stage the matching anatomical visualization.
    stage_anatomical_visualization(
        subject,
        anatomy_dir,
    )

    if copy_quantitative:
        missing_staged = stage_quantitative_data(
            subject,
            quantitative_dir,
        )

        if missing_staged:
            raise FileNotFoundError(
                "Missing required quantitative inputs:\n"
                + "\n".join(missing_staged)
            )

    # -----------------------------------------------------
    # Input paths
    # -----------------------------------------------------

    overlap_json_path = (
        quantitative_dir
        / f"{subject}_tumor_anatomical_overlap.json"
    )

    top_regions_json_path = (
        quantitative_dir
        / f"{subject}_top_affected_regions.json"
    )

    overlap_csv_path = (
        quantitative_dir
        / f"{subject}_tumor_anatomical_overlap.csv"
    )

    top_regions_csv_path = (
        quantitative_dir
        / f"{subject}_top_affected_regions.csv"
    )

    qc_csv_path = (
        quantitative_dir / f"{subject}_qc.csv"
    )

    volumes_csv_path = (
        quantitative_dir / f"{subject}_volumes.csv"
    )

    validation_path = (
        quantitative_dir
        / f"{subject}_validation_report.txt"
    )

    # Only these three inputs are essential for the current
    # quantitative summary calculations.
    required_files = [
        overlap_json_path,
        top_regions_json_path,
        overlap_csv_path,
    ]

    missing = [
        str(p) for p in required_files
        if not p.is_file()
    ]

    if missing:
        raise FileNotFoundError(
            "Required staged input files are missing:\n"
            + "\n".join(missing)
        )

    # -----------------------------------------------------
    # Load quantitative data
    # -----------------------------------------------------

    overlap_data = load_json(overlap_json_path)
    top_regions_data = load_json(top_regions_json_path)

    overlap_rows = load_csv(overlap_csv_path)

    qc_rows = (
        load_csv(qc_csv_path)
        if qc_csv_path.is_file()
        else []
    )

    validation_text = (
        load_text(validation_path)
        if validation_path.is_file()
        else None
    )

    # -----------------------------------------------------
    # Tumor component volumes
    # -----------------------------------------------------

    component_data = overlap_data.get(
        "tumor_components", {}
    )

    component_summary = {}

    for component, values in component_data.items():
        component_summary[component] = {
            "label_values": values.get(
                "tumor_label_values", []
            ),
            "voxel_count": values.get("voxel_count"),
            "volume_mm3": values.get("volume_mm3"),
            "volume_ml": values.get("volume_ml"),
        }

    consistency_checks = {}

    required_components = {
        "ET", "NET", "CC", "TC", "ED", "WT"
    }

    if required_components.issubset(component_summary):
        et = component_summary["ET"]["volume_mm3"] or 0
        net = component_summary["NET"]["volume_mm3"] or 0
        cc = component_summary["CC"]["volume_mm3"] or 0
        ed = component_summary["ED"]["volume_mm3"] or 0
        tc = component_summary["TC"]["volume_mm3"] or 0
        wt = component_summary["WT"]["volume_mm3"] or 0

        consistency_checks = {
            "TC_equals_ET_plus_NET_plus_CC":
                abs(tc - (et + net + cc)) < 1e-6,

            "WT_equals_TC_plus_ED":
                abs(wt - (tc + ed)) < 1e-6,

            "note": (
                "TC is ET + NET + CC. "
                "WT is ET + NET + CC + ED. "
                "Do not add TC or WT to the component volumes."
            ),
        }

    # -----------------------------------------------------
    # Anatomical overlap summaries
    # -----------------------------------------------------

    def numeric(row, key):
        try:
            return float(row.get(key, 0) or 0)
        except (TypeError, ValueError):
            return 0.0

    top_overlap_summary = {}

    for component in component_summary:
        rows = [
            row for row in overlap_rows
            if row.get("tumor_component") == component
        ]

        rows.sort(
            key=lambda r: numeric(
                r, "overlap_volume_ml"
            ),
            reverse=True,
        )

        top_overlap_summary[component] = [
            {
                "anatomy_label_id":
                    row.get("anatomy_label_id"),

                "anatomy_label_name":
                    row.get("anatomy_label_name"),

                "overlap_volume_ml":
                    numeric(row, "overlap_volume_ml"),

                "percent_tumor_in_anatomy":
                    numeric(
                        row, "percent_tumor_in_anatomy"
                    ),

                "percent_anatomy_occupied":
                    numeric(
                        row, "percent_anatomy_occupied"
                    ),
            }
            for row in rows[:5]
            if numeric(row, "overlap_volume_ml") > 0
        ]

    # top_regions_data is loaded because the file is required;
    # Stage 2 uses the CSV top-overlap summary instead of the
    # duplicated precomputed region dump.

    # -----------------------------------------------------
    # Optional SynthSeg QC
    # -----------------------------------------------------

    qc_summary = None

    if qc_rows:
        selected_qc = qc_rows[0]

        qc_summary = {
            "source_file": relative_to_case(
                qc_csv_path, case_dir
            ),

            "subject_row": selected_qc,

            "interpretation": (
                "These are SynthSeg regional quality-control "
                "scores, not diagnostic measures or "
                "tumor-confidence scores."
            ),
        }

    # -----------------------------------------------------
    # Alignment and slice metadata
    # -----------------------------------------------------

    metadata_files = [
        original_dir
        / f"{subject}_alignment_and_slice_metadata.json",

        segmentation_dir
        / f"{subject}_alignment_and_slice_metadata.json",
    ]

    alignment_metadata = {}

    for path in metadata_files:
        if path.exists():
            alignment_metadata[path.parent.name] = {
                "source_file": relative_to_case(
                    path, case_dir
                ),
                "data": load_json(path),
            }

    # -----------------------------------------------------
    # Image inventory
    # -----------------------------------------------------

    image_manifest = []

    for path in sorted(input_dir.rglob("*.png")):
        rel = path.relative_to(input_dir)
        parts = rel.parts

        entry = {
            "path": relative_to_case(path, case_dir),
            "filename": path.name,
            "category": parts[0] if parts else "other",
            "file_size_bytes": path.stat().st_size,
        }

        if (
            len(parts) >= 2
            and parts[0] == "02_tumor_segmentation"
        ):
            entry["component"] = parts[1]

        if (
            len(parts) >= 3
            and parts[0] == "02_tumor_segmentation"
        ):
            entry["sequence"] = parts[2]

        image_manifest.append(entry)

    # -----------------------------------------------------
    # Curated image selection
    # -----------------------------------------------------

    
    # -----------------------------------------------------
    # Curated image selection for Gemini
    # -----------------------------------------------------

    selected_images = []
    missing_expected_files = []

    original_unsegmented_count = 0
    segmentation_overlay_count = 0

    def add_selected_image(
        path,
        category,
        reason,
        **details,
    ):
        """Add an existing PNG to the Gemini selection."""

        entry = make_image_entry(
            path,
            case_dir,
            category,
            reason,
            **details,
        )

        entry["filename"] = path.name
        entry["file_size_bytes"] = path.stat().st_size

        selected_images.append(entry)

    # -----------------------------------------------------
    # 1. Original unsegmented MRI images
    # -----------------------------------------------------

    if not original_dir.is_dir():
        print(
            f"WARNING: Original MRI directory missing: "
            f"{original_dir}"
        )
    else:
        expected_originals = expected_original_mri_files(
            subject,
            original_dir,
        )

        for path in expected_originals:
            if not path.is_file():
                missing_expected_files.append(path.name)
                continue

            add_selected_image(
                path,
                "original_unsegmented_mri",
                "Original MRI visualization without tumor segmentation overlay.",
            )

        original_unsegmented_count = sum(
            1
            for entry in selected_images
            if entry.get("category") == "original_unsegmented_mri"
        )

    anatomy_filename = f"{subject}_combined_tumor_anatomy.png"
    anatomy_path = anatomy_dir / anatomy_filename
    if anatomy_path.is_file():
        add_selected_image(
            anatomy_path,
            "anatomical_visualization",
            (
                "Combined figure with original T1n, tumor-component "
                "overlays, and SynthSeg overlap table. Not proof of invasion."
            ),
            view="combined_anatomy",
        )
    else:
        print(
            f"WARNING: Anatomy figure not selected because it is missing: "
            f"{anatomy_path}"
        )

    print(
        f"Original unsegmented MRI images selected: "
        f"{original_unsegmented_count}"
    )

    if original_unsegmented_count != 17:
        print(
            "WARNING: Expected 17 original MRI PNGs, "
            f"but found {original_unsegmented_count}."
        )

    # -----------------------------------------------------
    # 2. Main segmentation components
    #
    # ET, NET, WT:
    #   T1n axial
    #   T1c axial
    #   T2f axial
    #   T2w axial
    #   T1c multiplanar
    #
    # Total = 15 images when all three components
    # have nonzero measured volumes.
    # -----------------------------------------------------

    main_components = ["ET", "NET", "WT"]

    axial_sequences = ["T1n", "T1c", "T2f", "T2w"]

    for component in main_components:

        volume = (
            component_summary.get(component, {})
            .get("volume_ml")
        )

        try:
            volume = float(volume)
        except (TypeError, ValueError):
            volume = None

        if volume is None:
            print(
                f"WARNING: {component} volume unavailable; "
                "its segmentation overlays will not be selected."
            )
            continue

        if volume <= 0:
            print(
                f"Skipping {component}: measured volume "
                f"is {volume:.3f} mL."
            )
            continue

        requested_images = [
            (sequence, "axial_overlay.png", "axial")
            for sequence in axial_sequences
        ]

        requested_images.append(
            (
                "T1c",
                "multiplanar_3x3_overlay.png",
                "multiplanar_3x3",
            )
        )

        for sequence, suffix, view in requested_images:

            filename = (
                f"{subject}_{component}_{sequence}_{suffix}"
            )

            path = find_image(case_dir, filename)

            if path is None:
                missing_expected_files.append(filename)
                continue

            add_selected_image(
                path,
                "tumor_segmentation_overlay",
                (
                    f"{component} {view} segmentation overlay "
                    f"on {sequence}; measured component volume "
                    f"{volume:.3f} mL."
                ),
                component=component,
                sequence=sequence,
                view=view,
            )

    # -----------------------------------------------------
    # 3. Secondary nonzero components
    #
    # CC and ED:
    #   T1c axial
    #   T1c multiplanar
    #
    # Maximum total segmentation images = 19.
    # -----------------------------------------------------

    secondary_components = ["CC", "ED"]

    secondary_nonzero = []

    for component in secondary_components:

        volume = (
            component_summary.get(component, {})
            .get("volume_ml")
        )

        try:
            volume = float(volume)
        except (TypeError, ValueError):
            volume = None

        if volume is None:
            print(
                f"WARNING: {component} volume unavailable; "
                "cannot determine whether to select its overlays."
            )
            continue

        if volume > 0:
            secondary_nonzero.append(
                (component, volume)
            )
        else:
            print(
                f"Skipping {component}: measured volume "
                f"is {volume:.3f} mL."
            )

    # If both CC and ED are present, retain both.
    # Their combined selection adds four images to the
    # 15 main-component images, reaching the cap of 19.
    #
    # If only one is present, select its two views.

    secondary_slots = max(
        0,
        19 - sum(
            5
            for component in main_components
            if (
                isinstance(
                    component_summary.get(component, {}).get(
                        "volume_ml"
                    ),
                    (int, float),
                )
                and component_summary[component]["volume_ml"] > 0
            )
        ),
    )

    for component, volume in secondary_nonzero:

        if secondary_slots < 2:
            print(
                f"Skipping {component}: segmentation image "
                "selection limit reached."
            )
            continue

        requested_images = [
            ("T1c", "axial_overlay.png", "axial"),
            (
                "T1c",
                "multiplanar_3x3_overlay.png",
                "multiplanar_3x3",
            ),
        ]

        for sequence, suffix, view in requested_images:

            filename = (
                f"{subject}_{component}_{sequence}_{suffix}"
            )

            path = find_image(case_dir, filename)

            if path is None:
                missing_expected_files.append(filename)
                continue

            add_selected_image(
                path,
                "small_component_segmentation_overlay",
                (
                    f"Small-component {component} segmentation "
                    f"overlay on T1c; measured component volume "
                    f"{volume:.3f} mL. Interpret cautiously and "
                    "verify against the original MRI."
                ),
                component=component,
                sequence=sequence,
                view=view,
            )

        secondary_slots -= 2

    # -----------------------------------------------------
    # 4. Enforce segmentation image cap
    # -----------------------------------------------------

    segmentation_entries = [
        image_entry
        for image_entry in selected_images
        if image_entry["category"] in {
            "tumor_segmentation_overlay",
            "small_component_segmentation_overlay",
        }
    ]

    segmentation_overlay_count = len(segmentation_entries)

    if segmentation_overlay_count > 19:
        raise RuntimeError(
            f"Segmentation selection exceeded 19 images: "
            f"{segmentation_overlay_count}"
        )

    # -----------------------------------------------------
    # 4A. Exclude QC-only images from Gemini
    #
    # The combined anatomy figure is uploaded. SynthSeg
    # validation and visual QC images remain staged only.
    # -----------------------------------------------------

    excluded_image_categories = {
        "synthseg_validation",
        "visual_qc",
    }

    excluded_filenames = {
        f"{subject}_synthseg_validation.png",
        f"{subject}_visual_qc.png",
    }

    before_exclusion = len(selected_images)

    selected_images = [
        entry
        for entry in selected_images
        if (
            entry.get("category") not in excluded_image_categories
            and entry.get("filename") not in excluded_filenames
        )
    ]

    excluded_count = before_exclusion - len(selected_images)

    # Recalculate counts after exclusion.
    original_unsegmented_count = sum(
        entry.get("category") == "original_unsegmented_mri"
        for entry in selected_images
    )

    segmentation_entries = [
        entry
        for entry in selected_images
        if entry.get("category") in {
            "tumor_segmentation_overlay",
            "small_component_segmentation_overlay",
        }
    ]

    segmentation_overlay_count = len(segmentation_entries)

    if segmentation_overlay_count > 19:
        raise RuntimeError(
            f"Segmentation selection exceeded 19 images: "
            f"{segmentation_overlay_count}"
        )

    print(
        f"Anatomical/QC images excluded from Gemini: "
        f"{excluded_count}"
    )
    # -----------------------------------------------------
    # 5. Selection metadata
    # -----------------------------------------------------

    selected_components = sorted({
        entry.get("component")
        for entry in segmentation_entries
        if entry.get("component")
    })

    selection_strategy = {
        "original_unsegmented_mri": (
            "The 17 required original MRI PNGs: four sequences x "
            "axial/coronal/sagittal/multiplanar, plus the matched "
            "axial comparison."
        ),
        "main_components": [
            "ET",
            "NET",
            "WT",
        ],
        "main_component_views": (
            "Axial overlays on T1n, T1c, T2f and T2w; "
            "plus T1c multiplanar views."
        ),
        "secondary_components": {
            "CC": (
                "If nonzero, select T1c axial and "
                "T1c multiplanar overlays."
            ),
            "ED": (
                "If nonzero, select T1c axial and "
                "T1c multiplanar overlays."
            ),
        },
        "excluded_components": {
            "TC": (
                "Composite of ET, NET and CC; excluded because "
                "the individual components and WT are retained."
            ),
        },
                "included_anatomy_figure": (
            f"{subject}_combined_tumor_anatomy.png"
        ),
        "excluded_png_categories": [
            "SynthSeg validation images",
            "Visual QC images",
            "Other PNG files outside original MRI, tumor segmentation, and the combined anatomy figure",
        ],
        "maximum_segmentation_overlay_count": 19,
    }

    print(
        f"Segmentation overlays selected: "
        f"{segmentation_overlay_count}"
    )
    print(
        f"Total Gemini images selected: "
        f"{len(selected_images)}"
    )

    if missing_expected_files:
        print(
            "WARNING: Some expected segmentation images "
            "were not found:"
        )
        for filename in missing_expected_files:
            print(f"  {filename}")


    # -----------------------------------------------------
    # Case summary
    # -----------------------------------------------------

    compact_alignment = compact_alignment_metadata(
        alignment_metadata
    )
    present_label_ids = overlap_data.get(
        "synthseg_label_ids_present"
    ) or []
    location_laterality_block = build_location_laterality_block(
        overlap_data,
        compact_alignment.get("tumour_laterality"),
        top_overlap_summary,
    )

    mask_path = find_tumor_mask(subject, overlap_data)
    whole_tumor_dimensions = (
        measure_whole_tumor_dimensions(mask_path) if mask_path else None
    )

    case_summary = {
        "subject_id": subject,

        "demographics": {
            "age": None,
            "sex": None,
            "note": (
                "No verified subject-level demographic data supplied."
            ),
        },

        "segmentation_label_definitions": {
            "0": "Background",
            "1": "ET",
            "2": "NET",
            "3": "CC",
            "4": "ED",
            "TC": "Union of labels 1, 2, and 3",
            "WT": "Union of labels 1, 2, 3, and 4",
        },

        "tumor_component_summary": component_summary,

        "whole_tumor_dimensions": whole_tumor_dimensions,

        "component_volume_consistency_checks":
            consistency_checks,

        "top_anatomical_overlaps_from_csv":
            top_overlap_summary,

        "anatomical_overlap_interpretation_note":
            overlap_data.get("interpretation_note"),

        "reference_grid": compact_reference_grid(
            overlap_data.get("reference_grid")
        ),

        "synthseg_label_count": len(present_label_ids),

        "synthseg_label_ids_missing_from_lut":
            overlap_data.get(
                "synthseg_label_ids_missing_from_lut"
            ) or [],

        "synthseg_regional_qc": compact_qc_summary(qc_summary),

        "tumour_laterality": compact_alignment.get(
            "tumour_laterality"
        ) or overlap_data.get("tumor_laterality"),

        "location_laterality_block": location_laterality_block,

        "segmentation_source": location_laterality_block.get(
            "segmentation_source"
        ),

        "display_orientation": compact_alignment.get(
            "display_orientation"
        ),

        "canonical_orientation": compact_alignment.get(
            "canonical_orientation"
        ),

        "validation_qc_excerpt": compact_validation_excerpt(
            validation_text
        ),

        "reporting_guardrails": [
            "Use only information supplied in the case data and images.",
            "Do not infer tumor histology or molecular subtype from images or segmentation.",
            "Do not treat contrast enhancement alone as evidence of high-grade tumor.",
            "Keep radiological grade as cannot be estimated unless necrosis, marked edema, and aggressive margins are actually visible.",
            "Compare T1n with T1c before describing enhancement or hemorrhage.",
            "Use the location_laterality_block for left/right and anterior/posterior, then confirm on the original MRI markers.",
            "Lock location to the original MRI and the top overlap regions, and separate epicenter from extent.",
            "Name pons, midbrain, or medulla from the MRI. Do not default a brainstem mass to pons.",
            "Treat subtle, punctate, and septal enhancement as present.",
            "Call cyst or necrosis from T2/FLAIR cavities even if CC volume is 0.",
            "Assess macroscopic hemorrhage on T1/T2 even when SWI is missing.",
            "Require upstream ventricular dilatation before calling hydrocephalus.",
            "Copy volumes only from this case summary, not from overlay image headers.",
            "Copy whole-tumor L x W x D only from whole_tumor_dimensions in this case summary.",
            "Do not infer enhancement solely from the ET segmentation label.",
            "Do not describe anatomical spatial overlap as histological invasion or infiltration.",
            "Write TC as TC (ET + NET + CC) and WT as WT (ET + NET + CC + ED).",
            "Do not interpret SynthSeg regional QC scores as diagnostic confidence.",
            "Do not invent age, sex, symptoms, clinical history, or pathology.",
            "Do not assume missing QC or validation data indicate a normal result.",
            "Treat the output as a research draft requiring radiologist review.",
        ],
    }

    # -----------------------------------------------------
    # Write outputs
    # -----------------------------------------------------

    summary_path = prepared_dir / "case_summary.json"
    manifest_path = prepared_dir / "image_manifest.json"
    selected_path = prepared_dir / "gemini_selected_images.json"

    summary_path.write_text(
        json.dumps(
            case_summary,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    manifest_path.write_text(
        json.dumps(
            {
                "subject_id": subject,
                "image_count": len(image_manifest),
                "images": image_manifest,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    
    selected_path.write_text(
        json.dumps(
            {
                "subject_id": subject,

                "selection_strategy": selection_strategy,

                "selected_image_count": len(selected_images),

                "original_unsegmented_image_count":
                    original_unsegmented_count,

                "segmentation_overlay_count":
                    segmentation_overlay_count,

                "selected_components":
                    selected_components,

                "maximum_segmentation_overlay_count": 19,

                "missing_expected_files":
                    missing_expected_files,

                "images": selected_images,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


    print("\nCASE DATA PREPARATION COMPLETE")
    print(f"Subject:            {subject}")
    print(f"Component groups:   {len(component_summary)}")
    print(f"Images inventoried: {len(image_manifest)}")
    print(
        f"Original MRI selected:       "
        f"{original_unsegmented_count}"
    )
    print(
        f"Segmentation overlays:       "
        f"{segmentation_overlay_count}"
    )
    print(
        f"Total Gemini images:         "
        f"{len(selected_images)}"
    )
    print(
        f"Missing expected PNGs:       "
        f"{len(missing_expected_files)}"
    )
    print(f"SynthSeg QC:        {'AVAILABLE' if qc_rows else 'NOT AVAILABLE'}")
    print(f"Validation report:  {'AVAILABLE' if validation_text else 'NOT AVAILABLE'}")
    print(f"TC/WT checks:       {consistency_checks}")
    if whole_tumor_dimensions:
        print(
            "WT LxWxD:           "
            f"{whole_tumor_dimensions['l_w_d_mm']} "
            f"({whole_tumor_dimensions['l_w_d_cm']})"
        )
    else:
        print("WT LxWxD:           NOT AVAILABLE")

    print("\nCreated:")
    print(f"  {summary_path}")
    print(f"  {manifest_path}")
    print(f"  {selected_path}")

    if not selected_images:
        print(
            "\nWARNING: No images were selected. "
            "Check image preparation and filename conventions."
        )

    return {
        "subject": subject,
        "status": "success",
        "image_count": len(image_manifest),
        "selected_image_count": len(selected_images),
        "synthseg_qc_available": bool(qc_rows),
        "validation_available": validation_text is not None,
    }


# ---------------------------------------------------------
# Batch processing
# ---------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description=(
            "Automatically stage available inputs and prepare "
            "Gemini case data for one or multiple BraTSPED subjects."
        )
    )

    group = parser.add_mutually_exclusive_group(
        required=True
    )

    group.add_argument(
        "--subject",
        help="Process one subject.",
    )

    group.add_argument(
        "--subjects",
        nargs="+",
        help="Process selected subjects.",
    )

    group.add_argument(
        "--all",
        action="store_true",
        help="Process all subjects with T1 MRI images.",
    )

    parser.add_argument(
        "--no-copy-quantitative",
        action="store_true",
        help="Do not automatically stage quantitative inputs.",
    )

    args = parser.parse_args()

    if args.subject:
        subjects = [args.subject]

    elif args.subjects:
        subjects = args.subjects

    else:
        subjects = discover_subjects()

    if not subjects:
        print("No subjects found.")
        sys.exit(1)

    subjects = list(dict.fromkeys(subjects))

    print("=" * 70)
    print("GEMINI CASE DATA PREPARATION")
    print("=" * 70)
    print(f"Project root: {NNUNET_ROOT}")
    print(f"Gemini root:  {GEMINI_ROOT}")
    print(f"Subjects:     {len(subjects)}")

    results = []

    for subject in subjects:
        try:
            result = prepare_subject(
                subject,
                copy_quantitative=not args.no_copy_quantitative,
            )

            results.append(result)

        except Exception as exc:
            print(f"\n[FAILED] {subject}: {exc}")

            results.append({
                "subject": subject,
                "status": "failed",
                "error": str(exc),
            })

    # -----------------------------------------------------
    # Batch summary
    # -----------------------------------------------------

    summary_dir = REPORTING_ROOT / "outputs"
    summary_dir.mkdir(parents=True, exist_ok=True)

    summary_path = (
        summary_dir / "gemini_case_preparation_summary.json"
    )

    summary = {
        "total_subjects": len(subjects),
        "successful": sum(
            r["status"] == "success" for r in results
        ),
        "failed": sum(
            r["status"] == "failed" for r in results
        ),
        "results": results,
    }

    summary_path.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    print("\n" + "=" * 70)
    print("BATCH PREPARATION SUMMARY")
    print("=" * 70)

    for result in results:
        print(
            f"{result['subject']:20s} "
            f"{result['status'].upper()}"
        )

    print(f"\nSuccessful: {summary['successful']}")
    print(f"Failed:     {summary['failed']}")
    print(f"Summary:    {summary_path}")

    if summary["failed"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
