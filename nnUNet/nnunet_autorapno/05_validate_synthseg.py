
import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import nibabel as nib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from nibabel.processing import resample_from_to


# =========================================================
# PROJECT PATHS
# =========================================================
print("\n\n\n\n Validating SynthSeg pipeline...-----------------------\n\n\n\n")


PROJECT_ROOT = Path(__file__).resolve().parents[1]

IMAGES_DIR = (
    PROJECT_ROOT
    / "nnUNet_raw/Dataset202_BraTS/imagesTr"
)

LABELS_DIR = (
    PROJECT_ROOT
    / "nnUNet_raw/Dataset202_BraTS/labelsTr"
)

SYNTHSEG_DIR = (
    PROJECT_ROOT
    / "brain_tumor_reporting/outputs/synthseg"
)

OUTPUT_DIR = SYNTHSEG_DIR / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# =========================================================
# UTILITY FUNCTIONS
# =========================================================

def print_image_info(name, img):

    print(f"\n{'=' * 60}")
    print(name)
    print("=" * 60)

    print("Shape:", img.shape)
    print("Voxel spacing:", img.header.get_zooms()[:3])
    print("Orientation:", nib.aff2axcodes(img.affine))
    print("Affine matrix:\n", img.affine)


def save_image_info(name, img, report):

    report.append(f"\n{name}")
    report.append(f"Shape: {img.shape}")
    report.append(f"Voxel spacing: {img.header.get_zooms()[:3]}")
    report.append(f"Orientation: {nib.aff2axcodes(img.affine)}")
    report.append(f"Affine:\n{img.affine}")


# =========================================================
# VALIDATE ONE SUBJECT
# =========================================================

def validate_subject(SUBJECT_ID):

    print("\n" + "=" * 70)
    print("SYNTHSEG VALIDATION")
    print("Subject:", SUBJECT_ID)
    print("=" * 70)

    # -----------------------------------------------------
    # Subject-specific paths
    # -----------------------------------------------------

    T1_PATH = IMAGES_DIR / f"{SUBJECT_ID}_0000.nii.gz"

    TUMOR_PATH = LABELS_DIR / f"{SUBJECT_ID}.nii.gz"

    SYNTHSEG_PATH = (
        SYNTHSEG_DIR / f"{SUBJECT_ID}_synthseg.nii.gz"
    )

    QC_PATH = (
        SYNTHSEG_DIR / f"{SUBJECT_ID}_qc.csv"
    )

    # -----------------------------------------------------
    # 1. Check required files
    # -----------------------------------------------------

    files = {
        "Original T1": T1_PATH,
        "Tumor mask": TUMOR_PATH,
        "SynthSeg output": SYNTHSEG_PATH,
    }

    print("\nChecking required files:")

    for name, path in files.items():

        status = "FOUND" if path.exists() else "MISSING"

        print(f"{name}: {status}")
        print(" ", path)

    missing = [
        name
        for name, path in files.items()
        if not path.exists()
    ]

    if missing:

        raise FileNotFoundError(
            "Missing required files: " + ", ".join(missing)
        )

    # -----------------------------------------------------
    # 2. Load NIfTI images
    # -----------------------------------------------------

    t1_img = nib.load(str(T1_PATH))
    tumor_img = nib.load(str(TUMOR_PATH))
    synth_img = nib.load(str(SYNTHSEG_PATH))

    report = [
        "SynthSeg validation report",
        f"Subject: {SUBJECT_ID}",
    ]

    for name, img in [
        ("Original T1", t1_img),
        ("Tumor mask", tumor_img),
        ("SynthSeg output", synth_img),
    ]:

        print_image_info(name, img)
        save_image_info(name, img, report)

    # -----------------------------------------------------
    # 3. Inspect anatomical labels
    # -----------------------------------------------------

    synth_data = np.asarray(synth_img.dataobj)

    labels, counts = np.unique(
        synth_data.astype(np.int32),
        return_counts=True
    )

    print("\nSynthSeg unique label count:", len(labels))
    print("\nLabel voxel counts:")

    for label, count in zip(labels, counts):

        print(
            f"Label {label:4d}: {count:10d} voxels"
        )

    report.append(
        f"\nNumber of unique SynthSeg labels: {len(labels)}"
    )

    label_csv = (
        OUTPUT_DIR / f"{SUBJECT_ID}_label_counts.csv"
    )

    with open(label_csv, "w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "label",
            "voxel_count"
        ])

        writer.writerows(
            zip(labels.tolist(), counts.tolist())
        )

    # -----------------------------------------------------
    # 4. Check physical-space alignment
    # -----------------------------------------------------

    print("\n" + "=" * 60)
    print("SPATIAL ALIGNMENT")
    print("=" * 60)

    same_synth_shape = (
        t1_img.shape == synth_img.shape
    )

    same_synth_affine = np.allclose(
        t1_img.affine,
        synth_img.affine,
        atol=1e-4
    )

    print("Same shape:", same_synth_shape)
    print("Same affine:", same_synth_affine)

    # Resample SynthSeg using nearest-neighbor interpolation.
    synth_on_t1 = resample_from_to(
        synth_img,
        t1_img,
        order=0
    )

    # Resample tumor mask using nearest-neighbor interpolation.
    tumor_on_t1 = resample_from_to(
        tumor_img,
        t1_img,
        order=0
    )

    synth_data_aligned = np.rint(
        synth_on_t1.get_fdata()
    ).astype(np.int32)

    tumor_data_aligned = np.rint(
        tumor_on_t1.get_fdata()
    ).astype(np.int32)

    t1_data = t1_img.get_fdata()

    synth_aligned = (
        synth_on_t1.shape == t1_img.shape
        and np.allclose(
            synth_on_t1.affine,
            t1_img.affine
        )
    )

    tumor_aligned = (
        tumor_on_t1.shape == t1_img.shape
        and np.allclose(
            tumor_on_t1.affine,
            t1_img.affine
        )
    )

    print("Resampled SynthSeg shape:", synth_data_aligned.shape)
    print("Original T1 shape:", t1_data.shape)

    print("SynthSeg now shares T1 grid:", synth_aligned)
    print("Tumor mask now shares T1 grid:", tumor_aligned)

    report.append("\nSpatial alignment")
    report.append(
        f"Original shape matches SynthSeg: {same_synth_shape}"
    )
    report.append(
        f"Original affine matches SynthSeg: {same_synth_affine}"
    )
    report.append(
        f"SynthSeg aligned to T1 grid: {synth_aligned}"
    )
    report.append(
        f"Tumor mask aligned to T1 grid: {tumor_aligned}"
    )
    report.append(
        "Resampling interpolation: nearest-neighbor"
    )

    # -----------------------------------------------------
    # 5. Select representative axial slice
    # -----------------------------------------------------

    tumor_voxels = np.argwhere(
        tumor_data_aligned > 0
    )

    if len(tumor_voxels) > 0:

        z = int(
            np.median(tumor_voxels[:, 2])
        )

        print("\nTumor-containing axial slice:", z)

    else:

        z = t1_data.shape[2] // 2

        print(
            "\nNo nonzero tumor labels found. "
            "Using center slice:",
            z
        )

    report.append(
        f"Displayed axial slice index: {z}"
    )

    # -----------------------------------------------------
    # 6. Create visualization
    # -----------------------------------------------------

    t1_slice = t1_data[:, :, z].T
    synth_slice = synth_data_aligned[:, :, z].T
    tumor_slice = tumor_data_aligned[:, :, z].T

    low, high = np.percentile(
        t1_data,
        [1, 99]
    )

    fig, axes = plt.subplots(
        2,
        2,
        figsize=(14, 12)
    )

    axes[0, 0].imshow(
        t1_slice,
        cmap="gray",
        origin="lower",
        vmin=low,
        vmax=high
    )

    axes[0, 0].set_title("Original T1 MRI")

    axes[0, 1].imshow(
        t1_slice,
        cmap="gray",
        origin="lower",
        vmin=low,
        vmax=high
    )

    axes[0, 1].imshow(
        synth_slice,
        cmap="nipy_spectral",
        alpha=0.40,
        origin="lower",
        interpolation="nearest"
    )

    axes[0, 1].set_title(
        "T1 + SynthSeg anatomical labels"
    )

    axes[1, 0].imshow(
        t1_slice,
        cmap="gray",
        origin="lower",
        vmin=low,
        vmax=high
    )

    axes[1, 0].imshow(
        tumor_slice > 0,
        cmap="autumn",
        alpha=0.50,
        origin="lower",
        interpolation="nearest"
    )

    axes[1, 0].set_title(
        "T1 + tumor mask"
    )

    axes[1, 1].imshow(
        t1_slice,
        cmap="gray",
        origin="lower",
        vmin=low,
        vmax=high
    )

    axes[1, 1].imshow(
        synth_slice,
        cmap="nipy_spectral",
        alpha=0.35,
        origin="lower",
        interpolation="nearest"
    )

    axes[1, 1].imshow(
        tumor_slice > 0,
        cmap="autumn",
        alpha=0.65,
        origin="lower",
        interpolation="nearest"
    )

    axes[1, 1].set_title(
        "T1 + SynthSeg + tumor mask"
    )

    for ax in axes.flat:
        ax.axis("off")

    fig.suptitle(
        f"{SUBJECT_ID} | Axial slice {z}",
        fontsize=15
    )

    plt.tight_layout()

    figure_path = (
        OUTPUT_DIR
        / f"{SUBJECT_ID}_synthseg_validation.png"
    )

    plt.savefig(
        figure_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    # -----------------------------------------------------
    # 7. Save validation report
    # -----------------------------------------------------

    report_path = (
        OUTPUT_DIR
        / f"{SUBJECT_ID}_validation_report.txt"
    )

    with open(report_path, "w") as f:

        f.write("\n".join(report))

    print("\n" + "=" * 60)
    print("VALIDATION FILES SAVED")
    print("=" * 60)

    print("Visualization:", figure_path)
    print("Label counts:", label_csv)
    print("Report:", report_path)

    if QC_PATH.exists():

        print("\nSynthSeg QC CSV:")

        with open(QC_PATH) as f:
            print(f.read())

    else:

        print(
            "\nSynthSeg QC CSV not found:",
            QC_PATH
        )

    print(
        f"\nValidation completed for {SUBJECT_ID}"
    )


# =========================================================
# COMMAND-LINE INTERFACE
# =========================================================

def main():

    global LABELS_DIR

    parser = argparse.ArgumentParser(
        description=(
            "Validate SynthSeg outputs for one or "
            "multiple BraTSPED subjects."
        )
    )

    group = parser.add_mutually_exclusive_group(
        required=True
    )

    group.add_argument(
        "--subject",
        type=str,
        help="Single subject ID"
    )

    group.add_argument(
        "--subjects",
        nargs="+",
        type=str,
        help="Multiple subject IDs"
    )

    group.add_argument(
        "--all",
        action="store_true",
        help="Validate all available SynthSeg outputs"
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

    args = parser.parse_args()

    if args.seg_dir:
        seg_dir = Path(args.seg_dir).expanduser()
        if not seg_dir.is_absolute():
            cwd_candidate = (Path.cwd() / seg_dir)
            nnunet_candidate = PROJECT_ROOT / seg_dir
            seg_dir = cwd_candidate if cwd_candidate.exists() else nnunet_candidate
        LABELS_DIR = seg_dir.resolve()
        if not LABELS_DIR.is_dir():
            raise FileNotFoundError(
                f"Segmentation directory not found: {LABELS_DIR}"
            )
        print(f"Using segmentation directory: {LABELS_DIR}")

    if args.subject:

        subjects = [args.subject]

    elif args.subjects:

        subjects = args.subjects

    else:

        subjects = sorted(
            p.name.replace("_synthseg.nii.gz", "")
            for p in SYNTHSEG_DIR.glob(
                "*_synthseg.nii.gz"
            )
        )

    # Remove duplicate IDs while preserving order.
    subjects = list(dict.fromkeys(subjects))

    if not subjects:

        print("No subjects found to validate.")
        sys.exit(1)

    print("\nSubjects selected:", len(subjects))

    successful = []
    failed = []

    # -----------------------------------------------------
    # Process each subject independently
    # -----------------------------------------------------

    for subject in subjects:

        print("\n" + "#" * 70)
        print("PROCESSING:", subject)
        print("#" * 70)

        try:

            validate_subject(subject)
            successful.append(subject)

        except Exception as e:

            print(
                f"\nERROR processing {subject}: {e}"
            )

            failed.append(subject)

    # -----------------------------------------------------
    # Batch summary
    # -----------------------------------------------------

    print("\n" + "=" * 60)
    print("BATCH VALIDATION SUMMARY")
    print("=" * 60)

    print("Total subjects:", len(subjects))
    print("Successful:", len(successful))
    print("Failed:", len(failed))

    if successful:

        print("\nSuccessful subjects:")

        for subject in successful:
            print(subject)

    if failed:

        print("\nFailed subjects:")

        for subject in failed:
            print(subject)

    summary_path = (
        OUTPUT_DIR / "batch_validation_summary.csv"
    )

    with open(summary_path, "w", newline="") as f:

        writer = csv.writer(f)

        writer.writerow([
            "subject",
            "status"
        ])

        writer.writerows(
            [(s, "SUCCESS") for s in successful]
            + [(s, "FAILED") for s in failed]
        )

    print("\nBatch summary saved:", summary_path)

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
