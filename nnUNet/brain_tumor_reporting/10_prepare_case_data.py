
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

print("\n\n\n\nPreparing structured case data for Gemini...-----------------------\n\n\n\n")

SCRIPT_DIR = Path(__file__).resolve().parent

# Project structure:
# auto-rapno/
# └── nnUNet/
#     └── brain_tumor_reporting/
#         └── 10_prepare_case_data.py

NNUNET_ROOT = SCRIPT_DIR.parent
PROJECT_ROOT = NNUNET_ROOT.parent

REPORTING_ROOT = SCRIPT_DIR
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
                    if str(row.get(column, "")).strip() == subject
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
                "TC and WT are composite totals; "
                "do not add them to their component volumes."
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

    precomputed_top_regions = {}

    for component, values in top_regions_data.items():
        if isinstance(values, dict):
            precomputed_top_regions[component] = values.get(
                "top_5_by_overlap_volume", []
            )
        else:
            precomputed_top_regions[component] = values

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
        original_pngs = sorted(
            path
            for path in original_dir.rglob("*.png")
            if path.is_file()
        )

        for path in original_pngs:
            add_selected_image(
                path,
                "original_unsegmented_mri",
                "Original MRI visualization without tumor segmentation overlay.",
            )

        original_unsegmented_count = len(original_pngs)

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
    # 4A. Explicitly exclude anatomical/QC images from Gemini
    #
    # These images remain staged and inventoried in
    # image_manifest.json, but are never uploaded to Gemini.
    # -----------------------------------------------------

    excluded_image_categories = {
        "anatomical_visualization",
        "synthseg_validation",
        "visual_qc",
    }

    excluded_filenames = {
        f"{subject}_combined_tumor_anatomy.png",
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
            "All PNG files found recursively in 01_original_mri."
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
                "excluded_png_categories": [
            "03_anatomical_visualizations",
            "Combined tumor anatomy",
            "SynthSeg validation images",
            "Visual QC images",
            "Other PNG files outside original MRI and tumor segmentation folders",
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

    case_summary = {
        "subject_id": subject,

        "purpose": (
            "Research-draft brain MRI report generation using "
            "four MRI sequences, tumor segmentation, anatomical "
            "overlap, and available QC data."
        ),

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

        "component_volume_consistency_checks":
            consistency_checks,

        "top_anatomical_overlaps_from_csv":
            top_overlap_summary,

        "precomputed_top_affected_regions":
            precomputed_top_regions,

        "anatomical_overlap_interpretation_note":
            overlap_data.get("interpretation_note"),

        "reference_grid":
            overlap_data.get("reference_grid"),

        "synthseg_label_ids_present":
            overlap_data.get("synthseg_label_ids_present"),

        "synthseg_label_ids_missing_from_lut":
            overlap_data.get(
                "synthseg_label_ids_missing_from_lut"
            ),

        "synthseg_regional_qc": qc_summary,

        "alignment_and_slice_metadata":
            alignment_metadata,

        "validation_report_text": validation_text,

        "available_optional_inputs": {
            "synthseg_qc_csv": qc_csv_path.is_file(),
            "validation_report": validation_path.is_file(),
            "top_affected_regions_csv":
                top_regions_csv_path.is_file(),
            "tumor_volumes_csv": volumes_csv_path.is_file(),
            "combined_tumor_anatomy_png":
                (
                    anatomy_dir
                    / f"{subject}_combined_tumor_anatomy.png"
                ).is_file(),
        },

        "source_files": {
            "tumor_anatomical_overlap_json":
                relative_to_case(overlap_json_path, case_dir),

            "tumor_anatomical_overlap_csv":
                relative_to_case(overlap_csv_path, case_dir),

            "top_affected_regions_json":
                relative_to_case(top_regions_json_path, case_dir),

            "top_affected_regions_csv": (
                relative_to_case(top_regions_csv_path, case_dir)
                if top_regions_csv_path.exists()
                else None
            ),

            "synthseg_qc_csv": (
                relative_to_case(qc_csv_path, case_dir)
                if qc_csv_path.exists()
                else None
            ),

            "synthseg_volumes_csv": (
                relative_to_case(volumes_csv_path, case_dir)
                if volumes_csv_path.exists()
                else None
            ),

            "validation_report": (
                relative_to_case(validation_path, case_dir)
                if validation_path.exists()
                else None
            ),

            "combined_tumor_anatomy_png": (
                relative_to_case(
                    anatomy_dir
                    / f"{subject}_combined_tumor_anatomy.png",
                    case_dir,
                )
                if (
                    anatomy_dir
                    / f"{subject}_combined_tumor_anatomy.png"
                ).is_file()
                else None
            ),
        },

        "reporting_guardrails": [
            "Use only information supplied in the case data and images.",
            "Do not infer tumor histology, molecular subtype, or grade.",
            "Do not infer enhancement solely from the ET segmentation label.",
            "Do not describe anatomical spatial overlap as histological invasion or infiltration.",
            "Distinguish tumor component volumes from composite TC and WT volumes.",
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
