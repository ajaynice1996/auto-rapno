#!/usr/bin/env python3

import argparse
from pathlib import Path
import json
import warnings

import nibabel as nib
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgba
from nibabel.processing import resample_from_to
from PIL import Image


# ============================================================
# 1. CONFIGURATION
# ============================================================

print("\n\n\n\nPreparing MRI and segmentation overlay inputs...-----------------------\n\n\n\n")

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
PROJECT_ROOT = NNUNET_ROOT.parent

SUBJECT = "BraTSPED_00005"

DATASET_DIR = NNUNET_ROOT / "nnUNet_raw" / "Dataset202_BraTS"
IMAGE_DIR = DATASET_DIR / "imagesTr"
MASK_DIR = DATASET_DIR / "labelsTr"
MASK_PATH = MASK_DIR / f"{SUBJECT}.nii.gz"

BASE_DIR = (
    NNUNET_ROOT
    / "brain_tumor_reporting"
    / "reporting"
    / "gemini"
    / SUBJECT
    / "llm_inputs"
)

ORIGINAL_DIR = BASE_DIR / "01_original_mri"
SEGMENTATION_DIR = BASE_DIR / "02_tumor_segmentation"

SEQUENCES = {
    "T1n": "0000",
    "T1c": "0001",
    "T2f": "0002",
    "T2w": "0003",
}

COMPONENTS = {
    "ET": [1],
    "NET": [2],
    "CC": [3],
    "ED": [4],
    "TC": [1, 2, 3],
    "WT": [1, 2, 3, 4],
}

COLORS = {
    "ET": "red",
    "NET": "lime",
    "CC": "dodgerblue",
    "ED": "yellow",
    "TC": "magenta",
    "WT": "cyan",
}

# Axial: 24 slices (4 x 6)
# Coronal: 20 slices (4 x 5)
# Sagittal: 20 slices (4 x 5)
SLICE_COUNTS = {
    "axial": 24,
    "coronal": 20,
    "sagittal": 20,
}

# Multiplanar: 3 slices per plane.
MULTIPLANAR_COUNT = 3

# Minimal panel gaps.
PANEL_WSPACE = 0.015
PANEL_HSPACE = 0.035

# Overlay appearance.
OVERLAY_ALPHA = 0.30
CONTOUR_WIDTH = 0.9
FIGURE_DPI = 140

# Preferred display sequences.
PREFERRED_SEQUENCE = {
    "ET": "T1c",
    "NET": "T2f",
    "CC": "T1c",
    "ED": "T2f",
    "TC": "T1c",
    "WT": "T2f",
}

# Gemini uses all original MRI collages, then a reduced overlay set.
GEMINI_MAIN_OVERLAY_COMPONENTS = ("ET", "NET", "WT")
GEMINI_SECONDARY_OVERLAY_COMPONENTS = ("CC", "ED")
GEMINI_AXIAL_SEQUENCES = ("T1n", "T1c", "T2f", "T2w")
ORIGINAL_PLANES = ("axial", "coronal", "sagittal")


# ============================================================
# 1A. ARGUMENTS AND SUBJECT AUTOMATION
# ============================================================

def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Prepare MRI and segmentation overlay inputs for Gemini reporting."
    )

    selection = parser.add_mutually_exclusive_group()

    selection.add_argument(
        "--subject",
        type=str,
        help="Process one subject, e.g. BraTSPED_00005."
    )

    selection.add_argument(
        "--subjects",
        nargs="+",
        type=str,
        help="Process multiple specific subjects."
    )

    selection.add_argument(
        "--limit",
        type=int,
        help="Process first N subjects from discovered list."
    )

    selection.add_argument(
        "--all",
        action="store_true",
        help="Process all available subjects."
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

    return parser.parse_args()


def discover_subjects():
    t1n_channel = SEQUENCES["T1n"]
    image_files = sorted(IMAGE_DIR.glob(f"*_{t1n_channel}.nii.gz"))
    return [f.name.replace(f"_{t1n_channel}.nii.gz", "") for f in image_files]


def configure_subject_context(subject_id):
    global SUBJECT, MASK_PATH, BASE_DIR, ORIGINAL_DIR, SEGMENTATION_DIR

    SUBJECT = subject_id
    MASK_PATH = MASK_DIR / f"{SUBJECT}.nii.gz"

    BASE_DIR = (
        NNUNET_ROOT
        / "brain_tumor_reporting"
        / "reporting"
        / "gemini"
        / SUBJECT
        / "llm_inputs"
    )
    ORIGINAL_DIR = BASE_DIR / "01_original_mri"
    SEGMENTATION_DIR = BASE_DIR / "02_tumor_segmentation"


# ============================================================
# 2. NIFTI LOADING AND PHYSICAL ALIGNMENT
# ============================================================

def load_nifti(path):
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    return nib.load(str(path))


def canonical_image(image):
    return nib.as_closest_canonical(image)


def same_geometry(image_a, image_b):
    return (
        image_a.shape == image_b.shape
        and np.allclose(
            image_a.affine,
            image_b.affine,
            atol=1e-4
        )
    )


def resample_to_reference(image, reference, order):
    """
    Resample an image to the exact reference grid.

    order=0: nearest-neighbour for discrete segmentation labels.
    order=1: linear interpolation for MRI intensities.
    """
    if same_geometry(image, reference):
        return image

    print(
        f"  Resampling {image.shape} to reference "
        f"{reference.shape}; interpolation order={order}"
    )

    return resample_from_to(
        image,
        (reference.shape, reference.affine),
        order=order
    )


def load_aligned_data():
    """
    T1n is the common reference grid.

    Native BraTS volumes are LPS. Convert every image and the tumour
    mask to canonical RAS before resampling so display laterality
    matches SynthSeg / NIfTI world coordinates.

    All MRI sequences are linearly resampled to T1n when necessary.
    Tumour labels are nearest-neighbour resampled to T1n.
    """

    print("\nLoading T1n as reference geometry...")

    t1n_path = IMAGE_DIR / f"{SUBJECT}_{SEQUENCES['T1n']}.nii.gz"
    native_reference = load_nifti(t1n_path)
    native_orientation = list(nib.aff2axcodes(native_reference.affine))

    print("Native T1n orientation:", native_orientation)

    # Display transforms below assume RAS: X=Right, Y=Anterior, Z=Superior.
    reference = canonical_image(native_reference)

    print("Canonical reference shape:", reference.shape)
    print("Canonical reference orientation:", nib.aff2axcodes(reference.affine))

    volumes = {}

    for sequence, channel in SEQUENCES.items():
        path = IMAGE_DIR / f"{SUBJECT}_{channel}.nii.gz"

        image = canonical_image(load_nifti(path))
        image = resample_to_reference(image, reference, order=1)

        volumes[sequence] = np.asarray(
            image.dataobj,
            dtype=np.float32
        )

        print(
            f"{sequence}: shape={image.shape}; "
            f"orientation={nib.aff2axcodes(image.affine)}"
        )

    print("\nLoading tumour segmentation...")

    mask_image = canonical_image(load_nifti(MASK_PATH))

    # Crucial: discrete labels must use nearest-neighbour interpolation.
    mask_image = resample_to_reference(
        mask_image,
        reference,
        order=0
    )

    label_map = np.rint(
        np.asarray(mask_image.dataobj)
    ).astype(np.int16)

    # Final strict geometry validation.
    for sequence in volumes:
        if volumes[sequence].shape != label_map.shape:
            raise RuntimeError(
                f"Shape mismatch after alignment: {sequence}"
            )

    print("\nAll sequences and segmentation are now on the canonical T1n RAS grid.")
    print("Unique segmentation labels:", np.unique(label_map))

    return reference, volumes, label_map, native_orientation


# ============================================================
# 3. DISPLAY ORIENTATION
# ============================================================

def display_slice(volume, plane, index):
    """
    Input volume is canonical RAS:
      X = Right
      Y = Anterior
      Z = Superior

    Display conventions:
      Axial: anterior at top, radiological left-right.
      Coronal: superior at top, radiological left-right.
      Sagittal: superior at top, anterior on displayed left.

    The identical transformation is applied to MRI and masks.
    Volumes must already be canonical RAS. Native LPS data must not
    be passed here: that combination reverses anterior/posterior and
    shows neurological rather than radiological left-right.
    """

    if plane == "axial":
        image = volume[:, :, index].T

    elif plane == "coronal":
        image = volume[:, index, :].T

    elif plane == "sagittal":
        image = volume[index, :, :].T

    else:
        raise ValueError(f"Unknown plane: {plane}")

    return np.flipud(np.fliplr(image))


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


def add_orientation_markers(ax, plane):
    """Burn radiological orientation letters into each displayed panel."""

    for text, x, y, ha, va in ORIENTATION_MARKERS[plane]:
        ax.text(
            x,
            y,
            text,
            transform=ax.transAxes,
            color="yellow",
            fontsize=8,
            fontweight="bold",
            ha=ha,
            va=va,
            zorder=5,
        )


def robust_limits(volume):
    valid = volume[np.isfinite(volume) & (volume != 0)]

    if valid.size == 0:
        return 0.0, 1.0

    low, high = np.percentile(valid, [1, 99])

    if high <= low:
        high = low + 1

    return float(low), float(high)


# ============================================================
# 4. TUMOUR BOUNDING BOX AND SLICE SELECTION
# ============================================================

def get_tumour_bbox(label_map):
    coordinates = np.argwhere(label_map > 0)

    if coordinates.size == 0:
        raise ValueError("Tumour segmentation is empty.")

    return coordinates.min(axis=0), coordinates.max(axis=0)


def select_slices(low, high, requested, dimension):
    """
    Select evenly distributed, unique slices across the tumour extent,
    with a small margin outside the bounding box.
    """

    margin = max(
        1,
        int(round((high - low + 1) * 0.05))
    )

    start = max(0, low - margin)
    stop = min(dimension - 1, high + margin)

    available = stop - start + 1
    count = min(requested, available)

    selected = np.linspace(start, stop, count)
    return np.unique(np.rint(selected).astype(int)).tolist()


def select_multiplanar_slices(low, high, dimension):
    center = int(round((low + high) / 2))
    offset = max(1, int(round(max(2, high - low) / 8)))

    return sorted(set([
        max(0, min(dimension - 1, center - offset)),
        center,
        max(0, min(dimension - 1, center + offset)),
    ]))


def get_ras_coordinate(affine, xyz):
    point = nib.affines.apply_affine(
        affine,
        np.asarray(xyz, dtype=float)
    )

    return [round(float(v), 2) for v in point]


def tumour_laterality(affine, label_map, midline_tolerance_mm=5.0):
    """
    Assign left / right / midline from RAS X relative to the volume
    centre. SynthSeg uses the same world coordinates, so this laterality
    is the anatomical reference for reporting.
    """

    coordinates = np.argwhere(label_map > 0)

    if coordinates.size == 0:
        return {
            "side": "none",
            "centroid_ras_mm": None,
            "midline_ras_x_mm": None,
            "offset_from_midline_mm": None,
            "left_voxel_count": 0,
            "right_voxel_count": 0,
        }

    centroid_voxel = coordinates.mean(axis=0)
    centroid_ras = nib.affines.apply_affine(affine, centroid_voxel)

    shape = np.asarray(label_map.shape, dtype=float)
    midline_voxel = (shape - 1.0) / 2.0
    midline_ras = nib.affines.apply_affine(affine, midline_voxel)

    offset_mm = float(centroid_ras[0] - midline_ras[0])

    if abs(offset_mm) < midline_tolerance_mm:
        side = "midline"
    elif offset_mm < 0:
        # RAS: smaller / more negative X is patient left.
        side = "left"
    else:
        side = "right"

    voxel_ras_x = nib.affines.apply_affine(
        affine,
        coordinates.astype(float)
    )[:, 0]

    left_voxel_count = int(np.count_nonzero(voxel_ras_x < midline_ras[0]))
    right_voxel_count = int(np.count_nonzero(voxel_ras_x > midline_ras[0]))

    return {
        "side": side,
        "centroid_voxel_xyz": [round(float(v), 2) for v in centroid_voxel],
        "centroid_ras_mm": [round(float(v), 2) for v in centroid_ras],
        "midline_ras_x_mm": round(float(midline_ras[0]), 2),
        "offset_from_midline_mm": round(offset_mm, 2),
        "left_voxel_count": left_voxel_count,
        "right_voxel_count": right_voxel_count,
        "convention": (
            "Patient laterality from NIfTI RAS coordinates. "
            "Negative offset from midline is left."
        ),
    }


def create_slice_selection(label_map):
    bbox_min, bbox_max = get_tumour_bbox(label_map)

    xdim, ydim, zdim = label_map.shape

    selected = {
        "axial": select_slices(
            int(bbox_min[2]), int(bbox_max[2]),
            SLICE_COUNTS["axial"], zdim
        ),
        "coronal": select_slices(
            int(bbox_min[1]), int(bbox_max[1]),
            SLICE_COUNTS["coronal"], ydim
        ),
        "sagittal": select_slices(
            int(bbox_min[0]), int(bbox_max[0]),
            SLICE_COUNTS["sagittal"], xdim
        ),
    }

    multiplanar = {
        "axial": select_multiplanar_slices(
            int(bbox_min[2]), int(bbox_max[2]), zdim
        ),
        "coronal": select_multiplanar_slices(
            int(bbox_min[1]), int(bbox_max[1]), ydim
        ),
        "sagittal": select_multiplanar_slices(
            int(bbox_min[0]), int(bbox_max[0]), xdim
        ),
    }

    center = np.rint(
        (bbox_min + bbox_max) / 2
    ).astype(int).tolist()

    return bbox_min, bbox_max, selected, multiplanar, center


# ============================================================
# 5. FIGURE LAYOUT
# ============================================================

def create_axes(rows, columns, cell_size=2.5):
    fig, axes = plt.subplots(
        rows,
        columns,
        figsize=(columns * cell_size, rows * cell_size),
        squeeze=False
    )

    for ax in axes.flat:
        ax.set_axis_off()

    return fig, axes


def finish_figure(fig, output_path, title, title_color="black"):
    fig.suptitle(
        title,
        fontsize=14,
        fontweight="bold",
        color=title_color,
        y=0.99
    )

    # Reduce unnecessary margins and spacing.
    fig.subplots_adjust(
        left=0.005,
        right=0.995,
        bottom=0.005,
        top=0.94,
        wspace=PANEL_WSPACE,
        hspace=PANEL_HSPACE
    )

    fig.savefig(
        output_path,
        dpi=FIGURE_DPI,
        bbox_inches="tight",
        pad_inches=0.02
    )

    plt.close(fig)
    optimize_saved_png(output_path)

    print("Saved:", output_path)


def optimize_saved_png(output_path):
    """Store RGB PNGs so later Gemini uploads start from smaller files."""

    with Image.open(output_path) as image:
        rgb = image.convert("RGB")
        rgb.save(output_path, format="PNG", optimize=True)


def add_slice_title(ax, plane, index):
    ax.set_title(
        f"{plane.capitalize()} {index}",
        fontsize=7,
        pad=2
    )


# ============================================================
# 6. ORIGINAL MRI COLLAGES
# ============================================================

def save_original_plane(
    volume, sequence, plane, indices, output_path
):
    columns = 6 if plane == "axial" else 5
    rows = 4

    fig, axes = create_axes(rows, columns)
    vmin, vmax = robust_limits(volume)

    for n, index in enumerate(indices):
        ax = axes.flat[n]

        image = display_slice(volume, plane, index)

        ax.imshow(
            image,
            cmap="gray",
            vmin=vmin,
            vmax=vmax,
            origin="upper"
        )

        add_orientation_markers(ax, plane)
        add_slice_title(ax, plane, index)

    finish_figure(
        fig,
        output_path,
        f"{SUBJECT} | {sequence} | Original MRI | {plane.capitalize()}"
    )


def save_original_multiplanar(
    volume, sequence, multiplanar, output_path
):
    fig, axes = create_axes(3, 3, cell_size=3)
    vmin, vmax = robust_limits(volume)

    for row, plane in enumerate(
        ["axial", "coronal", "sagittal"]
    ):
        for col, index in enumerate(multiplanar[plane]):
            image = display_slice(volume, plane, index)

            axes[row, col].imshow(
                image,
                cmap="gray",
                vmin=vmin,
                vmax=vmax,
                origin="upper"
            )

            add_orientation_markers(axes[row, col], plane)
            add_slice_title(axes[row, col], plane, index)

    finish_figure(
        fig,
        output_path,
        f"{SUBJECT} | {sequence} | Multiplanar Original MRI"
    )


def save_matched_axial(volumes, axial_indices, output_path):
    rows = len(volumes)
    columns = len(axial_indices)

    fig, axes = create_axes(rows, columns, cell_size=1.4)

    for row, (sequence, volume) in enumerate(volumes.items()):
        vmin, vmax = robust_limits(volume)

        for col, index in enumerate(axial_indices):
            image = display_slice(volume, "axial", index)

            axes[row, col].imshow(
                image,
                cmap="gray",
                vmin=vmin,
                vmax=vmax,
                origin="upper"
            )

            add_orientation_markers(axes[row, col], "axial")

            if row == 0:
                axes[row, col].set_title(
                    f"Z={index}", fontsize=7
                )

            if col == 0:
                axes[row, col].set_ylabel(
                    sequence,
                    fontsize=10
                )

    finish_figure(
        fig,
        output_path,
        f"{SUBJECT} | Matched Axial MRI Comparison"
    )


# ============================================================
# 7. SEGMENTATION OVERLAYS
# ============================================================

def overlay_slice(
    ax,
    volume,
    component_mask,
    plane,
    index,
    component,
    vmin,
    vmax
):
    """
    Both MRI and mask are already aligned to the T1n reference grid.
    The exact same slice extraction and orientation transform is used.
    """

    image = display_slice(volume, plane, index)

    mask_2d = display_slice(
        component_mask.astype(np.uint8),
        plane,
        index
    )

    ax.imshow(
        image,
        cmap="gray",
        vmin=vmin,
        vmax=vmax,
        origin="upper"
    )

    if np.any(mask_2d):
        color = COLORS[component]

        rgba = np.zeros(
            (mask_2d.shape[0], mask_2d.shape[1], 4),
            dtype=float
        )

        rgba[mask_2d > 0] = to_rgba(
            color,
            alpha=OVERLAY_ALPHA
        )

        ax.imshow(
            rgba,
            origin="upper"
        )

        # Contour is calculated from the same displayed mask.
        # ax.contour(
        #     mask_2d.astype(float),
        #     levels=[0.5],
        #     colors=[color],
        #     linewidths=CONTOUR_WIDTH,
        #     origin="upper"
        # )

    add_orientation_markers(ax, plane)
    ax.set_xticks([])
    ax.set_yticks([])


def save_component_plane(
    volume,
    component_mask,
    sequence,
    component,
    plane,
    indices,
    output_path
):
    columns = 6 if plane == "axial" else 5
    rows = 4

    fig, axes = create_axes(rows, columns)

    vmin, vmax = robust_limits(volume)
    voxel_count = int(component_mask.sum())

    present = voxel_count > 0

    for n, index in enumerate(indices):
        ax = axes.flat[n]

        overlay_slice(
            ax,
            volume,
            component_mask,
            plane,
            index,
            component,
            vmin,
            vmax
        )

        add_slice_title(ax, plane, index)

    # Absent-component status is in the title, never over the MRI.
    if present:
        title = (
            f"{SUBJECT} | {component} on {sequence} | "
            f"{plane.capitalize()} | {voxel_count:,} voxels"
        )
        title_color = "black"
    else:
        title = (
            f"{SUBJECT} | {component} NOT PRESENT IN SEGMENTATION | "
            f"{sequence} | {plane.capitalize()}"
        )
        title_color = "darkred"

    finish_figure(
        fig,
        output_path,
        title,
        title_color
    )


def save_component_multiplanar(
    volume,
    component_mask,
    sequence,
    component,
    multiplanar,
    output_path
):
    fig, axes = create_axes(3, 3, cell_size=3)

    vmin, vmax = robust_limits(volume)
    voxel_count = int(component_mask.sum())

    for row, plane in enumerate(
        ["axial", "coronal", "sagittal"]
    ):
        for col, index in enumerate(multiplanar[plane]):
            ax = axes[row, col]

            overlay_slice(
                ax,
                volume,
                component_mask,
                plane,
                index,
                component,
                vmin,
                vmax
            )

            add_slice_title(ax, plane, index)

    if voxel_count > 0:
        title = (
            f"{SUBJECT} | {component} on {sequence} | "
            f"Multiplanar | {voxel_count:,} voxels"
        )
        title_color = "black"
    else:
        title = (
            f"{SUBJECT} | {component} NOT PRESENT IN SEGMENTATION | "
            f"{sequence} | Multiplanar"
        )
        title_color = "darkred"

    finish_figure(
        fig,
        output_path,
        title,
        title_color
    )


# ============================================================
# 8. GEMINI FILE SET
# ============================================================

def required_gemini_overlays(component_metadata):
    """
    Match 10_prepare_case_data.py:
      ET/NET/WT: axial overlays on all four sequences + T1c multiplanar
      CC/ED: T1c axial + T1c multiplanar when the component is present
      TC is not generated
    """

    specs = []

    for component in GEMINI_MAIN_OVERLAY_COMPONENTS:
        if not component_metadata.get(component, {}).get("present"):
            continue

        for sequence in GEMINI_AXIAL_SEQUENCES:
            specs.append((component, sequence, "axial"))

        specs.append((component, "T1c", "multiplanar_3x3"))

    secondary_slots = 4

    for component in GEMINI_SECONDARY_OVERLAY_COMPONENTS:
        if not component_metadata.get(component, {}).get("present"):
            continue
        if secondary_slots < 2:
            break

        specs.append((component, "T1c", "axial"))
        specs.append((component, "T1c", "multiplanar_3x3"))
        secondary_slots -= 2

    return specs


def remove_unused_overlay_pngs(generated_overlays):
    keep = {path.resolve() for path in generated_overlays}
    removed = 0

    if not SEGMENTATION_DIR.is_dir():
        return removed

    for path in SEGMENTATION_DIR.rglob("*.png"):
        if path.resolve() not in keep:
            path.unlink()
            removed += 1

    return removed


# ============================================================
# 9. MAIN
# ============================================================

def process_current_subject():

    ORIGINAL_DIR.mkdir(parents=True, exist_ok=True)
    SEGMENTATION_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 75)
    print("MRI + TUMOUR SEGMENTATION INPUT PREPARATION")
    print("Subject:", SUBJECT)
    print("=" * 75)

    # --------------------------------------------------------
    # Load and physically align all data.
    # --------------------------------------------------------

    reference, volumes, label_map, native_orientation = load_aligned_data()

    (
        bbox_min,
        bbox_max,
        selected,
        multiplanar,
        center
    ) = create_slice_selection(label_map)

    laterality = tumour_laterality(reference.affine, label_map)

    print("\nTumour bounding box:")
    print("Minimum:", bbox_min.tolist())
    print("Maximum:", bbox_max.tolist())
    print("Centre:", center)
    print(
        "Tumour laterality from RAS:",
        laterality["side"],
        "| offset mm:",
        laterality["offset_from_midline_mm"],
    )

    print("\nSelected slice counts:")
    for plane, indices in selected.items():
        print(f"  {plane}: {len(indices)}")

    print("\nMultiplanar positions:")
    print(multiplanar)

    # --------------------------------------------------------
    # Original MRI
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("A. GENERATING ORIGINAL MRI COLLAGES")
    print("=" * 75)

    for sequence, volume in volumes.items():

        sequence_dir = ORIGINAL_DIR / sequence
        sequence_dir.mkdir(parents=True, exist_ok=True)

        for plane, indices in selected.items():

            output = (
                sequence_dir
                / f"{SUBJECT}_{sequence}_{plane}_collage.png"
            )

            save_original_plane(
                volume,
                sequence,
                plane,
                indices,
                output
            )

        output = (
            sequence_dir
            / f"{SUBJECT}_{sequence}_multiplanar_3x3.png"
        )

        save_original_multiplanar(
            volume,
            sequence,
            multiplanar,
            output
        )

    # Preserve existing matched axial image.
    # New output has a different filename.
    matched_output = (
        ORIGINAL_DIR
        / f"{SUBJECT}_matched_axial_comparison_v3.png"
    )

    save_matched_axial(
        volumes,
        selected["axial"],
        matched_output
    )

    # --------------------------------------------------------
    # Segmentation component overlays
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("B. GENERATING GEMINI-REQUIRED SEGMENTATION OVERLAYS")
    print("=" * 75)

    component_metadata = {}
    component_masks = {}

    for component, labels in COMPONENTS.items():

        component_mask = np.isin(
            label_map,
            labels
        ).astype(np.uint8)

        voxel_count = int(component_mask.sum())
        present = voxel_count > 0
        component_masks[component] = component_mask

        component_metadata[component] = {
            "source_labels": labels,
            "voxel_count": voxel_count,
            "present": present,
            "preferred_sequence": PREFERRED_SEQUENCE[component],
            "colour": COLORS[component],
        }

        print(
            f"\n{component}: {voxel_count:,} voxels | "
            f"{'PRESENT' if present else 'NOT PRESENT'}"
        )

    overlay_specs = required_gemini_overlays(component_metadata)
    generated_overlays = []

    for component, sequence, view in overlay_specs:
        output_dir = (
            SEGMENTATION_DIR
            / component
            / sequence
        )
        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        if view == "multiplanar_3x3":
            output = (
                output_dir
                / f"{SUBJECT}_{component}_{sequence}_multiplanar_3x3_overlay.png"
            )
            save_component_multiplanar(
                volumes[sequence],
                component_masks[component],
                sequence,
                component,
                multiplanar,
                output
            )
        else:
            output = (
                output_dir
                / f"{SUBJECT}_{component}_{sequence}_{view}_overlay.png"
            )
            save_component_plane(
                volumes[sequence],
                component_masks[component],
                sequence,
                component,
                view,
                selected[view],
                output
            )

        generated_overlays.append(output)

    removed = remove_unused_overlay_pngs(generated_overlays)
    if removed:
        print(f"\nRemoved {removed} unused overlay PNG(s).")

    # --------------------------------------------------------
    # Metadata
    # --------------------------------------------------------

    metadata = {
        "subject": SUBJECT,
        "reference_sequence": "T1n",
        "native_orientation": native_orientation,
        "reference_orientation": list(
            nib.aff2axcodes(reference.affine)
        ),
        "canonical_orientation": "RAS",
        "reference_shape": list(reference.shape),
        "reference_affine": reference.affine.tolist(),
        "mask_interpolation": "nearest-neighbour",
        "mri_interpolation_if_resampled": "linear",
        "display_orientation": {
            "axial": "Anterior at top; radiological left-right (R on viewer left)",
            "coronal": "Superior at top; radiological left-right (R on viewer left)",
            "sagittal": "Superior at top; anterior on displayed left",
            "markers": "R/L/A/P/S/I letters are burned into every panel",
        },
        "tumour_laterality": laterality,
        "tumour_bbox_min_voxel": bbox_min.tolist(),
        "tumour_bbox_max_voxel": bbox_max.tolist(),
        "tumour_center_voxel_xyz": center,
        "tumour_center_ras_mm": get_ras_coordinate(
            reference.affine,
            center
        ),
        "selected_slice_indices": selected,
        "multiplanar_slice_indices": multiplanar,
        "sequence_channels": SEQUENCES,
        "component_definitions": component_metadata,
        "overlay_colours": COLORS,
        "overlay_alpha": OVERLAY_ALPHA,
        "preferred_display_sequence": PREFERRED_SEQUENCE,
        "notes": [
            "Native BraTS NIfTI orientation is LPS; volumes are reoriented to canonical RAS before display.",
            "All MRI sequences and tumour labels are aligned to the canonical T1n RAS grid.",
            "MRI intensity images use linear interpolation if resampling is needed.",
            "Segmentation labels use nearest-neighbour interpolation.",
            "The same slice indices and display transforms are used for MRI and masks.",
            "Axial and coronal panels use radiological convention: patient right is on the viewer left.",
            "Tumour laterality is computed from RAS coordinates and should match SynthSeg left/right labels.",
            "TC is the union of labels 1, 2 and 3.",
            "WT is the union of labels 1, 2, 3 and 4.",
            "TC and WT are derived masks, not independent tumour classes.",
            "Spatial overlap does not establish histological invasion.",
            "All overlays are research visualizations requiring expert review.",
            "Only Gemini-required original MRI collages and selected overlays are written.",
        ],
        "generated_overlay_count": len(generated_overlays),
        "generated_overlay_files": [
            path.name for path in generated_overlays
        ],
    }

    for output_dir in [ORIGINAL_DIR, SEGMENTATION_DIR]:
        metadata_path = (
            output_dir / f"{SUBJECT}_alignment_and_slice_metadata.json"
        )

        metadata_path.write_text(
            json.dumps(metadata, indent=2),
            encoding="utf-8"
        )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("ALL OUTPUTS GENERATED")
    print("=" * 75)

    print("\nOriginal MRI:")
    print(ORIGINAL_DIR)
    print("  4 sequences x 4 collages = 16 PNGs")
    print("  1 matched axial comparison PNG")

    print("\nTumour segmentation:")
    print(SEGMENTATION_DIR)
    print(
        f"  Gemini-required overlays only: {len(generated_overlays)} PNGs"
    )
    print("  Unused components, sequences, and views are not generated.")

    print("\nComponent status:")
    for component, details in component_metadata.items():
        print(
            f"  {component}: "
            f"{'PRESENT' if details['present'] else 'NOT PRESENT'} "
            f"({details['voxel_count']:,} voxels)"
        )

    print("\nMetadata saved in both output folders.")
    print("Please visually inspect the overlays before Gemini ingestion.")


def main():
    global MASK_DIR

    args = parse_arguments()

    if args.seg_dir:
        seg_dir = Path(args.seg_dir).expanduser()
        if not seg_dir.is_absolute():
            cwd_candidate = (Path.cwd() / seg_dir)
            nnunet_candidate = NNUNET_ROOT / seg_dir
            seg_dir = cwd_candidate if cwd_candidate.exists() else nnunet_candidate
        MASK_DIR = seg_dir.resolve()
        if not MASK_DIR.is_dir():
            raise FileNotFoundError(
                f"Segmentation directory not found: {MASK_DIR}"
            )

    print("Segmentation directory:", MASK_DIR)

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
        # Preserve previous default behavior.
        selected_subjects = [SUBJECT]

    selected_subjects = list(dict.fromkeys(selected_subjects))

    missing_subjects = [
        subject for subject in selected_subjects
        if subject not in available_subjects
    ]
    if missing_subjects:
        raise ValueError(f"Subjects not found: {missing_subjects}")

    print("=" * 75)
    print("MRI + TUMOUR SEGMENTATION INPUT PREPARATION (BATCH MODE)")
    print("Total available subjects:", len(available_subjects))
    print("Selected subjects:", len(selected_subjects))
    print("=" * 75)

    failed = []
    for subject_id in selected_subjects:
        try:
            configure_subject_context(subject_id)
            process_current_subject()
        except Exception as error:
            failed.append(subject_id)
            print(f"\n[ERROR] {subject_id}: {error}")

    if failed:
        print("\nFailed subjects:", ", ".join(failed))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
