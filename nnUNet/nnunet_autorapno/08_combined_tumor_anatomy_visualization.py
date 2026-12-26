from pathlib import Path
import argparse
import csv
import json

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt

from nibabel.processing import resample_from_to
from matplotlib.patches import Patch

print("\n\n\n\nInitializing Tumor–Anatomy Visualization...-----------------------\n\n\n\n")

ROOT = Path(__file__).resolve().parents[1]

IMAGE_DIR = ROOT / "nnUNet_raw/Dataset202_BraTS/imagesTr"
LABEL_DIR = ROOT / "nnUNet_raw/Dataset202_BraTS/labelsTr"
PREDICTION_DIR = ROOT / "nnUNet_results/prediction"
ENSEMBLE_DIR = ROOT / "nnUNet_results/Dataset202_BraTS/class_ensembles"
SYNTHSEG_DIR = ROOT / "brain_tumor_reporting/outputs/synthseg"

OVERLAP_DIR = ROOT / "brain_tumor_reporting/outputs/tumor_anatomical_overlap"
OUTPUT_DIR = ROOT / "brain_tumor_reporting/outputs/visualization"
CASE_ROOT = ROOT / "brain_tumor_reporting/reporting/gemini"


def discover_subjects():
    """Discover available subject IDs from T1n files."""

    image_files = sorted(
        IMAGE_DIR.glob("*_0000.nii.gz")
    )

    return [
        file.name.replace("_0000.nii.gz", "")
        for file in image_files
    ]


def parse_arguments():
    parser = argparse.ArgumentParser(
        description=(
            "Combined tumor burden and anatomical overlap visualization"
        )
    )

    selection = parser.add_mutually_exclusive_group(required=False)

    selection.add_argument(
        "--subject",
        type=str,
        help="Process one subject, e.g. BraTSPED_00002",
    )

    selection.add_argument(
        "--subjects",
        nargs="+",
        type=str,
        help="Process multiple specific subjects.",
    )

    selection.add_argument(
        "--limit",
        type=int,
        help="Process first N subjects from discovered list.",
    )

    selection.add_argument(
        "--all",
        action="store_true",
        help="Process all available subjects.",
    )

    parser.add_argument(
        "--seg-dir",
        type=str,
        default=None,
        help=(
            "Optional segmentation directory containing subject masks "
            "named like <subject>.nii.gz. Defaults to labelsTr_all."
        ),
    )

    parser.add_argument(
        "--match-reports",
        action="store_true",
        help=(
            "Use the segmentation mask and overlap values from each "
            "subject's computed case summary and report inputs."
        ),
    )

    return parser.parse_args()


# BraTS tumor labels
TUMOR_LABELS = {
    1: ("ET", (1.0, 0.0, 0.0)),
    2: ("NET", (0.0, 0.8, 0.2)),
    3: ("CC", (0.0, 0.5, 1.0)),
    4: ("ED", (1.0, 0.8, 0.0)),
}


def load_on_t1_grid(path, reference, is_label=True):
    """Resample image onto the canonical T1 reference grid."""

    img = nib.as_closest_canonical(nib.load(str(path)))

    aligned = resample_from_to(
        img,
        (reference.shape, reference.affine),
        order=0 if is_label else 1,
    )

    data = aligned.get_fdata()

    if is_label:
        return np.rint(data).astype(np.int32)

    return data


def get_slice_indices(tumor):
    """Select the slice containing the largest WT area per orientation."""

    wt = tumor > 0

    if not np.any(wt):
        center = np.array(tumor.shape) // 2
        return tuple(int(x) for x in center)

    sagittal = int(np.argmax(np.sum(wt, axis=(1, 2))))
    coronal = int(np.argmax(np.sum(wt, axis=(0, 2))))
    axial = int(np.argmax(np.sum(wt, axis=(0, 1))))

    return sagittal, coronal, axial


def calculate_tumor_volumes(tumor, affine):
    """Calculate ET, NET, CC, ED, TC and WT volumes in mL."""

    voxel_volume_mm3 = abs(np.linalg.det(affine[:3, :3]))

    component_masks = {
        "ET": tumor == 1,
        "NET": tumor == 2,
        "CC": tumor == 3,
        "ED": tumor == 4,
        "TC": np.isin(tumor, [1, 2, 3]),
        "WT": np.isin(tumor, [1, 2, 3, 4]),
    }

    results = {}

    for name, mask in component_masks.items():

        voxel_count = int(np.count_nonzero(mask))

        volume_ml = (
            voxel_count * voxel_volume_mm3 / 1000.0
        )

        results[name] = {
            "voxels": voxel_count,
            "volume_ml": volume_ml,
            "status": "Present" if voxel_count > 0 else "Absent",
        }

    return results


def extract_plane(data, orientation, index):
    """
    Display a canonical RAS volume in radiological convention.

    Axial/coronal: anterior or superior at top; patient right on viewer left.
    Sagittal: superior at top; anterior on displayed left.
    """

    plane = orientation.lower()

    if plane == "axial":
        image = data[:, :, index].T
    elif plane == "coronal":
        image = data[:, index, :].T
    else:
        image = data[index, :, :].T

    return np.flipud(np.fliplr(image))


def crop_planes_to_brain(planes, margin=6):
    """Crop displayed planes to the brain so axial padding matches other views."""

    reference = planes[0]
    mask = reference > 0

    if not np.any(mask):
        return planes

    rows = np.any(mask, axis=1)
    cols = np.any(mask, axis=0)
    row_idx = np.where(rows)[0]
    col_idx = np.where(cols)[0]

    rmin = max(0, int(row_idx[0]) - margin)
    rmax = min(reference.shape[0], int(row_idx[-1]) + margin + 1)
    cmin = max(0, int(col_idx[0]) - margin)
    cmax = min(reference.shape[1], int(col_idx[-1]) + margin + 1)

    return [
        plane[rmin:rmax, cmin:cmax]
        for plane in planes
    ]


ORIENTATION_MARKERS = {
    "axial": (
        ("R", 0.03, 0.50, "left", "center"),
        ("L", 0.97, 0.50, "right", "center"),
        ("A", 0.50, 0.97, "center", "top"),
        ("P", 0.50, 0.03, "center", "bottom"),
    ),
    "coronal": (
        ("R", 0.03, 0.50, "left", "center"),
        ("L", 0.97, 0.50, "right", "center"),
        ("S", 0.50, 0.97, "center", "top"),
        ("I", 0.50, 0.03, "center", "bottom"),
    ),
    "sagittal": (
        ("A", 0.03, 0.50, "left", "center"),
        ("P", 0.97, 0.50, "right", "center"),
        ("S", 0.50, 0.97, "center", "top"),
        ("I", 0.50, 0.03, "center", "bottom"),
    ),
}


def add_orientation_markers(ax, orientation):
    plane = orientation.lower()

    for text, x, y, ha, va in ORIENTATION_MARKERS[plane]:
        ax.text(
            x,
            y,
            text,
            transform=ax.transAxes,
            color="yellow",
            fontsize=10,
            fontweight="bold",
            ha=ha,
            va=va,
            zorder=5,
        )


def make_tumor_overlay(tumor_plane):

    rgba = np.zeros((*tumor_plane.shape, 4), dtype=float)

    for label, (_, color) in TUMOR_LABELS.items():

        mask = tumor_plane == label

        rgba[mask, :3] = color
        rgba[mask, 3] = 0.65

    return rgba


def load_wt_overlap(csv_path):
    """Load WT anatomical overlap records from the CSV."""

    if not csv_path.exists():
        raise FileNotFoundError(
            f"Missing overlap CSV: {csv_path}"
        )

    records = []

    with open(csv_path, "r", newline="") as f:

        reader = csv.DictReader(f)

        required = {
            "tumor_component",
            "anatomy_label_id",
            "anatomy_label_name",
            "overlap_volume_ml",
            "percent_anatomy_occupied",
            "percent_tumor_in_anatomy",
        }

        missing = required - set(reader.fieldnames or [])

        if missing:
            raise ValueError(
                f"Missing CSV columns: {sorted(missing)}"
            )

        for row in reader:

            if row["tumor_component"] == "WT":
                records.append(row)

    if not records:
        raise ValueError("No WT rows found in overlap CSV.")

    return records


def select_top_wt_regions(wt_rows, top_k=5):
    """Select top WT-overlapping anatomical regions for a subject.

    Ranking follows overlap volume first and then percent of anatomy occupied,
    matching the overlap analysis behavior used in the reporting pipeline.
    """

    ranked = sorted(
        wt_rows,
        key=lambda row: (
            float(row["overlap_volume_mm3"]),
            float(row["percent_anatomy_occupied"]),
        ),
        reverse=True,
    )

    nonzero = [
        row for row in ranked
        if int(float(row["overlap_voxels"])) > 0
    ]

    selected = nonzero[:top_k]

    if len(selected) < top_k:
        selected_ids = {
            int(row["anatomy_label_id"])
            for row in selected
        }
        for row in ranked:
            label_id = int(row["anatomy_label_id"])
            if label_id in selected_ids:
                continue
            selected.append(row)
            selected_ids.add(label_id)
            if len(selected) >= top_k:
                break

    regions = []

    for row in selected:
        regions.append({
            "label_id": int(row["anatomy_label_id"]),
            "label_name": row["anatomy_label_name"],
            "row": row,
        })

    return regions


def style_table(table, left_align_first_col=False):
    """Apply the shared publication table styling."""

    table.auto_set_font_size(False)
    table.set_fontsize(10)

    for (row_idx, col_idx), cell in table.get_celld().items():
        cell.set_edgecolor("#4d4d4d")
        cell.set_linewidth(0.6)
        cell.PAD = 0.04
        if row_idx == 0:
            cell.set_facecolor("#e7eef5")
            cell.set_text_props(fontweight="bold", ha="center")
        else:
            cell.set_facecolor("#f7f7f7" if row_idx % 2 == 0 else "white")
            if left_align_first_col and col_idx == 0:
                cell.set_text_props(ha="left")


def add_volume_summary(ax, tumor_volumes):
    """Display ET, NET, CC, ED, TC and WT as a compact table."""

    ax.axis("off")

    names = ["ET", "NET", "CC", "ED", "TC", "WT"]
    columns = ["Measurement", *names]
    rows = [
        ["Volume (mL)"] + [
            f"{tumor_volumes[name]['volume_ml']:.3f}"
            for name in names
        ],
        ["Status"] + [
            tumor_volumes[name]["status"]
            for name in names
        ],
    ]

    table = ax.table(
        cellText=rows,
        colLabels=columns,
        cellLoc="center",
        loc="center",
        colWidths=[0.16, 0.14, 0.14, 0.14, 0.14, 0.14, 0.14],
        bbox=[0.06, 0.08, 0.88, 0.78],
    )

    style_table(table, left_align_first_col=True)

    for col_idx, name in enumerate(names, start=1):
        status = tumor_volumes[name]["status"]
        status_cell = table[(2, col_idx)]
        status_cell.set_text_props(
            color="#1b7a32" if status == "Present" else "#b42318",
            fontweight="bold",
            ha="center",
        )

    ax.set_title(
        "Tumor component volumes",
        fontsize=10,
        pad=4,
    )


def add_quantitative_table(ax, selected_regions):

    ax.axis("off")

    columns = [
        "Anatomical region",
        "Overlap (mL)",
        "Anatomy occupied (%)",
        "Tumor in region (%)",
    ]

    rows = []

    for region in selected_regions:

        row = region["row"]
        rows.append([
            region["label_name"],
            f"{float(row['overlap_volume_ml']):.3f}",
            f"{float(row['percent_anatomy_occupied']):.2f}",
            f"{float(row['percent_tumor_in_anatomy']):.2f}",
        ])

    table = ax.table(
        cellText=rows,
        colLabels=columns,
        cellLoc="center",
        loc="center",
        colWidths=[0.34, 0.18, 0.24, 0.24],
        bbox=[0.06, 0.04, 0.88, 0.78],
    )

    style_table(table, left_align_first_col=True)

    ax.set_title(
        "Whole tumor (WT) - top 5 anatomical overlap regions",
        fontsize=10,
        pad=4,
    )


def component_counts(mask):
    return tuple(int(np.count_nonzero(mask == label)) for label in (1, 2, 3, 4))


def load_case_summary(subject):
    path = CASE_ROOT / subject / "prepared" / "case_summary.json"
    if not path.exists():
        return None
    return json.loads(path.read_text())


def report_component_counts(summary):
    volumes = summary["tumor_component_summary"]
    return tuple(
        int(volumes[name]["voxel_count"])
        for name in ("ET", "NET", "CC", "ED")
    )


def resolve_report_mask(subject, summary):
    target = report_component_counts(summary)
    candidates = [
        ENSEMBLE_DIR / f"{subject}.nii.gz",
        LABEL_DIR / f"{subject}.nii.gz",
        PREDICTION_DIR / f"{subject}.nii.gz",
    ]

    for path in candidates:
        if not path.exists():
            continue
        mask = np.rint(nib.load(str(path)).get_fdata()).astype(np.int32)
        if component_counts(mask) == target:
            return path

    raise FileNotFoundError(
        f"No segmentation mask matches the computed report volumes for {subject}: {target}"
    )


def resolve_report_overlap_csv(subject):
    report_csv = (
        CASE_ROOT
        / subject
        / "llm_inputs"
        / "04_quantitative_data"
        / f"{subject}_tumor_anatomical_overlap.csv"
    )
    if report_csv.exists():
        return report_csv

    fallback = (
        OVERLAP_DIR
        / subject
        / f"{subject}_tumor_anatomical_overlap.csv"
    )
    if fallback.exists():
        return fallback

    raise FileNotFoundError(
        f"Missing report overlap CSV for {subject}"
    )


def main(subject, label_dir, match_reports=False):

    t1_path = IMAGE_DIR / f"{subject}_0000.nii.gz"
    tumor_path = label_dir / f"{subject}.nii.gz"

    synthseg_path = (
        SYNTHSEG_DIR / f"{subject}_synthseg.nii.gz"
    )

    overlap_csv = (
        OVERLAP_DIR
        / subject
        / f"{subject}_tumor_anatomical_overlap.csv"
    )

    if match_reports:
        summary = load_case_summary(subject)
        if summary is None:
            raise FileNotFoundError(
                f"Missing computed case summary for {subject}"
            )
        tumor_path = resolve_report_mask(subject, summary)
        overlap_csv = resolve_report_overlap_csv(subject)
        print("Matched computed report mask:", tumor_path)
        print("Matched computed report overlap:", overlap_csv)

    # Check all input files
    for path in (
        t1_path,
        tumor_path,
        synthseg_path,
        overlap_csv,
    ):

        if not path.exists():
            raise FileNotFoundError(
                f"Missing input file: {path}"
            )

    # Load canonical T1 reference
    t1_img = nib.as_closest_canonical(
        nib.load(str(t1_path))
    )

    t1 = t1_img.get_fdata()

    # Resample tumor and SynthSeg to T1 reference grid
    tumor = load_on_t1_grid(
        tumor_path,
        t1_img,
    )

    synthseg = load_on_t1_grid(
        synthseg_path,
        t1_img,
    )

    if not (
        t1.shape == tumor.shape == synthseg.shape
    ):
        raise ValueError(
            "T1, tumor, and SynthSeg arrays are not aligned."
        )

    # Calculate tumor component volumes
    tumor_volumes = calculate_tumor_volumes(
        tumor,
        t1_img.affine,
    )

    # Load quantitative WT overlap results
    wt_rows = load_wt_overlap(overlap_csv)
    selected_regions = select_top_wt_regions(wt_rows, top_k=5)

    # Select tumor-centered slices
    indices = get_slice_indices(tumor)

    orientations = [
        ("Axial", indices[2]),
        ("Coronal", indices[1]),
        ("Sagittal", indices[0]),
    ]

    # Robust MRI intensity window
    nonzero = t1[t1 > 0]

    if nonzero.size:
        vmin, vmax = np.percentile(
            nonzero,
            [1, 99],
        )
    else:
        vmin, vmax = 0, 1

    # Create figure
    # Compact publication layout: volume table, two MRI rows, legend, overlap table
    fig = plt.figure(figsize=(15.6, 11.8))

    gs = fig.add_gridspec(
        4,
        1,
        height_ratios=[0.20, 1.52, 0.055, 0.40],
        hspace=0.10,
        top=0.94,
        bottom=0.055,
        left=0.08,
        right=0.96,
    )

    volume_ax = fig.add_subplot(gs[0])
    add_volume_summary(volume_ax, tumor_volumes)

    cropped_views = []
    for orientation, index in orientations:
        t1_plane = extract_plane(t1, orientation, index)
        tumor_plane = extract_plane(tumor, orientation, index)
        t1_plane, tumor_plane = crop_planes_to_brain(
            [t1_plane, tumor_plane]
        )
        cropped_views.append((orientation, index, t1_plane, tumor_plane))

    width_ratios = [
        plane.shape[1] / max(plane.shape[0], 1)
        for _, _, plane, _ in cropped_views
    ]

    mri_gs = gs[1].subgridspec(
        2,
        3,
        hspace=0.035,
        wspace=0.06,
        width_ratios=width_ratios,
    )

    # Row 1: Original T1n without segmentation
    axes_original = [
        fig.add_subplot(mri_gs[0, i])
        for i in range(3)
    ]

    # Row 2: T1n with tumor segmentation
    axes_overlay = [
        fig.add_subplot(mri_gs[1, i])
        for i in range(3)
    ]

    # Draw axial, coronal, sagittal views
    # ============================================================
    # ROW 1: ORIGINAL T1 MRI WITHOUT TUMOR OR ANATOMY OVERLAY
    # ROW 2: SAME T1 MRI WITH TUMOR COMPONENT OVERLAY ONLY
    # ============================================================

    for ax_original, ax_overlay, (orientation, index, t1_plane, tumor_plane) in zip(
        axes_original,
        axes_overlay,
        cropped_views,
    ):

        # --------------------------------------------------------
        # ROW 1: Original T1n MRI
        # --------------------------------------------------------

        ax_original.imshow(
            t1_plane,
            cmap="gray",
            origin="upper",
            vmin=vmin,
            vmax=vmax,
        )

        add_orientation_markers(ax_original, orientation)

        ax_original.set_title(
            orientation,
            fontsize=10,
            pad=3,
        )

        ax_original.axis("off")

        # --------------------------------------------------------
        # ROW 2: Tumor segmentation
        # --------------------------------------------------------

        ax_overlay.imshow(
            t1_plane,
            cmap="gray",
            origin="upper",
            vmin=vmin,
            vmax=vmax,
        )

        # Tumor component overlay only: ET, NET, CC, ED.
        ax_overlay.imshow(
            make_tumor_overlay(tumor_plane),
            origin="upper",
        )

        add_orientation_markers(ax_overlay, orientation)
        ax_overlay.axis("off")

    axes_original[0].annotate(
        "T1n",
        xy=(-0.10, 0.50),
        xycoords="axes fraction",
        rotation=90,
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
    )
    axes_overlay[0].annotate(
        "Overlay",
        xy=(-0.10, 0.50),
        xycoords="axes fraction",
        rotation=90,
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
    )

    # Tumor component legend only
    tumor_handles = [
        Patch(
            facecolor=color,
            edgecolor="black",
            label=name,
        )
        for name, color in TUMOR_LABELS.values()
    ]

    legend_ax = fig.add_subplot(gs[2])
    legend_ax.axis("off")
    legend_ax.legend(
        handles=tumor_handles,
        loc="center",
        ncol=4,
        fontsize=10,
        frameon=False,
        borderaxespad=0.0,
        handlelength=1.2,
        columnspacing=1.2,
    )

    # Quantitative anatomical overlap table
    table_ax = fig.add_subplot(gs[3])

    add_quantitative_table(
        table_ax,
        selected_regions,
    )

    fig.suptitle(
        f"{subject}: Tumor burden and anatomical overlap",
        fontsize=10,
        fontweight="bold",
        y=0.985,
    )

    fig.text(
        0.5,
        0.018,
        "Spatial overlap does not establish histological tumor invasion.",
        ha="center",
        fontsize=10,
        style="italic",
    )

    # Save figure
    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        OUTPUT_DIR
        / f"{subject}_combined_tumor_anatomy.png"
    )

    plt.savefig(
        output_path,
        dpi=300,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close(fig)

    # Terminal report
    print("\nSubject:", subject)
    print("T1 shape:", t1.shape)
    print("Tumor labels:", np.unique(tumor).tolist())
    print("SynthSeg labels:", len(np.unique(synthseg)))
    print("Selected slices:", orientations)

    print("\n========== TUMOR VOLUME SUMMARY ==========")

    for name, values in tumor_volumes.items():

        print(
            f"{name}: "
            f"{values['volume_ml']:.3f} mL | "
            f"{values['status']} | "
            f"{values['voxels']} voxels"
        )

    print("\nWT anatomical regions included in visualization:", len(selected_regions))

    print("Top WT overlap regions:")
    for region in selected_regions:
        row = region["row"]
        print(
            f"  - {region['label_name']} (ID {region['label_id']}): "
            f"{float(row['overlap_volume_ml']):.3f} mL"
        )

    print("T1 orientation:", nib.aff2axcodes(t1_img.affine))
    print("Display: radiological RAS, R on viewer left")
    print("\nCombined visualization saved:")
    print(output_path)


if __name__ == "__main__":

    args = parse_arguments()

    label_dir = LABEL_DIR
    if args.seg_dir:
        seg_dir = Path(args.seg_dir).expanduser()
        if not seg_dir.is_absolute():
            cwd_candidate = (Path.cwd() / seg_dir)
            nnunet_candidate = ROOT / seg_dir
            seg_dir = cwd_candidate if cwd_candidate.exists() else nnunet_candidate
        label_dir = seg_dir.resolve()
        if not label_dir.is_dir():
            raise FileNotFoundError(
                f"Segmentation directory not found: {label_dir}"
            )

    available_subjects = discover_subjects()
    if not available_subjects:
        raise RuntimeError(f"No subjects found in {IMAGE_DIR}")

    if args.subject:
        selected_subjects = [args.subject]
    elif args.subjects:
        selected_subjects = args.subjects
    elif args.limit is not None:
        if args.limit < 1:
            raise ValueError("--limit must be at least 1.")
        selected_subjects = available_subjects[:args.limit]
    elif args.all:
        selected_subjects = available_subjects
    else:
        # Preserve previous behavior as default.
        selected_subjects = ["BraTSPED_00002"]

    selected_subjects = list(dict.fromkeys(selected_subjects))

    missing_subjects = [
        subject for subject in selected_subjects
        if subject not in available_subjects
    ]
    if missing_subjects:
        raise ValueError(
            f"Subjects not found: {missing_subjects}"
        )

    print("\nCombined Tumor-Anatomy Visualization")
    print("Available subjects:", len(available_subjects))
    print("Selected subjects:", len(selected_subjects))
    print("Segmentation directory:", label_dir)
    print("Match computed reports:", args.match_reports)

    failed = []

    for subject_id in selected_subjects:
        try:
            main(subject_id, label_dir, match_reports=args.match_reports)
        except Exception as error:
            failed.append(subject_id)
            print(f"\n[ERROR] {subject_id}: {error}")

    if failed:
        print("\nFailed subjects:", ", ".join(failed))
        raise SystemExit(1)

