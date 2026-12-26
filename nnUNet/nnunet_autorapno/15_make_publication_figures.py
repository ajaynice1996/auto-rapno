#!/usr/bin/env python3
"""Create the manuscript figures in nnUNet/Publicationfigures."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = NNUNET_ROOT / "Publicationfigures"
SUBJECT_DIR = OUTPUT_DIR / "subjects"
FIGURE2_SUBJECT_DIR = SUBJECT_DIR / "Figure2"
FIGURE3_SUBJECT_DIR = SUBJECT_DIR / "Figure3"
VAL_FILE = NNUNET_ROOT / "brain_tumor_reporting" / "VAL.TXT"
IMAGE_DIR = NNUNET_ROOT / "nnUNet_raw" / "Dataset202_BraTS" / "imagesTr"
LABEL_DIR = NNUNET_ROOT / "nnUNet_raw" / "Dataset202_BraTS" / "labelsTr"
ENSEMBLE_DIR = NNUNET_ROOT / "nnUNet_results" / "Dataset202_BraTS" / "class_ensembles"
SYNTHSEG_DIR = NNUNET_ROOT / "brain_tumor_reporting" / "outputs" / "synthseg"
GEMINI_DIR = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "gemini"

EXAMPLE_SUBJECT = "BraTSPED_00029"
FIGURE2_SUBJECTS = ["BraTSPED_00029", "BraTSPED_00028"]
FIGURE3_SUBJECTS = ["BraTSPED_00029", "BraTSPED_00005", "BraTSPED_00003"]
REPORT_SUBJECTS = [
    "BraTSPED_00003",
    "BraTSPED_00005",
    "BraTSPED_00010",
    "BraTSPED_00017",
    "BraTSPED_00028",
    "BraTSPED_00029",
    "BraTSPED_00032",
    "BraTSPED_00039",
]
DPI = 300
FONT = 10

FOUR_CLASS_MODELS = [
    ("nnU-Net", NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetPlans__3d_fullres/fold_2/predictions"),
    ("ResEncUNet-L", NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNetTrainer__nnUNetResEncUNetLPlans__3d_fullres/fold_2/predictions"),
    ("Primus V2S", NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNet_PrimusV2S_Trainer__nnUNetPlans__3d_fullres/fold_2/predictions"),
    ("Primus V3S", NNUNET_ROOT / "nnUNet_results/Dataset202_BraTS/nnUNet_PrimusV3S_Trainer__nnUNetPlans__3d_fullres/fold_2/predictions"),
]
ET_MODEL_DIR = (
    NNUNET_ROOT
    / "nnUNet_results_ET/Dataset202_BraTS/nnUNetTrainer_500epochs__nnUNetResEncUNetLPlans__3d_fullres/fold_2/predictions"
)
SEQUENCES = [("T1n", "0000"), ("T1c", "0001"), ("T2w", "0002"), ("T2-FLAIR", "0003")]

CLASS_LABELS = {"ET": 1, "NET": 2, "CC": 3, "ED": 4}
CLASS_COLORS = {
    1: (0.90, 0.12, 0.12),
    2: (0.20, 0.75, 0.25),
    3: (0.15, 0.45, 0.95),
    4: (0.95, 0.80, 0.10),
}
METRIC_ORDER = ["ET", "NET", "CC", "ED", "TC", "WT"]


def val_subjects() -> list[str]:
    return re.findall(r"BraTSPED_\d+", VAL_FILE.read_text())


def load_volume(path: Path) -> np.ndarray:
    image = nib.as_closest_canonical(nib.load(str(path)))
    return np.asanyarray(image.dataobj)


def dice_binary(pred: np.ndarray, gt: np.ndarray) -> float:
    denominator = int(pred.sum()) + int(gt.sum())
    if denominator == 0:
        return 1.0
    return float(2 * np.count_nonzero(pred & gt) / denominator)


def class_mask(volume: np.ndarray, name: str) -> np.ndarray:
    if name == "TC":
        return np.isin(volume, [1, 2, 3])
    if name == "WT":
        return volume > 0
    return volume == CLASS_LABELS[name]


def score_volume(pred: np.ndarray, gt: np.ndarray) -> dict[str, float]:
    return {name: dice_binary(class_mask(pred, name), class_mask(gt, name)) for name in METRIC_ORDER}


def mean_scores(rows: list[dict[str, float]]) -> dict[str, float]:
    return {name: float(np.mean([row[name] for row in rows])) for name in METRIC_ORDER}


def robust_window(volume: np.ndarray) -> tuple[float, float]:
    nonzero = volume[volume > 0]
    if nonzero.size == 0:
        return 0.0, 1.0
    low, high = np.percentile(nonzero, [1, 99])
    if high <= low:
        return float(volume.min()), float(volume.max() or 1.0)
    return float(low), float(high)


def extract_plane(data: np.ndarray, orientation: str, index: int) -> np.ndarray:
    plane = orientation.lower()
    if plane == "axial":
        image = data[:, :, index].T
    elif plane == "coronal":
        image = data[:, index, :].T
    else:
        image = data[index, :, :].T
    return np.flipud(np.fliplr(image))


def crop_planes(planes: list[np.ndarray], margin: int = 6) -> list[np.ndarray]:
    reference = planes[0]
    mask = reference > 0
    if not np.any(mask):
        return planes
    rows = np.where(np.any(mask, axis=1))[0]
    cols = np.where(np.any(mask, axis=0))[0]
    rmin = max(0, int(rows[0]) - margin)
    rmax = min(reference.shape[0], int(rows[-1]) + margin + 1)
    cmin = max(0, int(cols[0]) - margin)
    cmax = min(reference.shape[1], int(cols[-1]) + margin + 1)
    return [plane[rmin:rmax, cmin:cmax] for plane in planes]


ORIENTATION_MARKERS = {
    "axial": (("R", 0.04, 0.50, "left"), ("L", 0.96, 0.50, "right"), ("A", 0.50, 0.96, "center"), ("P", 0.50, 0.04, "center")),
    "coronal": (("R", 0.04, 0.50, "left"), ("L", 0.96, 0.50, "right"), ("S", 0.50, 0.96, "center"), ("I", 0.50, 0.04, "center")),
    "sagittal": (("A", 0.04, 0.50, "left"), ("P", 0.96, 0.50, "right"), ("S", 0.50, 0.96, "center"), ("I", 0.50, 0.04, "center")),
}


def add_markers(ax, orientation: str) -> None:
    for text, x, y, ha in ORIENTATION_MARKERS[orientation]:
        ax.text(x, y, text, transform=ax.transAxes, color="yellow", fontsize=FONT, fontweight="bold", ha=ha, va="center")


def overlay_rgba(label_plane: np.ndarray, binary: bool = False) -> np.ndarray:
    rgba = np.zeros((*label_plane.shape, 4), dtype=float)
    if binary:
        mask = label_plane > 0
        rgba[mask, :3] = CLASS_COLORS[1]
        rgba[mask, 3] = 0.55
        return rgba
    for label, color in CLASS_COLORS.items():
        mask = label_plane == label
        rgba[mask, :3] = color
        rgba[mask, 3] = 0.58
    return rgba


def largest_slice(mask: np.ndarray, axis: int) -> int:
    if not np.any(mask):
        return mask.shape[axis] // 2
    axes = tuple(i for i in range(3) if i != axis)
    return int(np.argmax(np.sum(mask, axis=axes)))


def style_table(table, header_color="#d9e3ee") -> None:
    table.auto_set_font_size(False)
    table.set_fontsize(FONT)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#8a8a8a")
        cell.set_linewidth(0.6)
        if row == 0:
            cell.set_facecolor(header_color)
            cell.set_text_props(fontweight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#f6f8fa")
        cell.PAD = 0.04


def compute_all_scores(subjects: list[str]) -> dict[str, dict[str, float]]:
    collectors: dict[str, list[dict[str, float]]] = {name: [] for name, _ in FOUR_CLASS_MODELS}
    collectors["ET-only"] = []
    collectors["Class ensemble"] = []
    case_rows = []

    for subject in subjects:
        gt = load_volume(LABEL_DIR / f"{subject}.nii.gz").astype(np.uint8)
        for name, folder in FOUR_CLASS_MODELS:
            pred = load_volume(folder / f"{subject}.nii.gz").astype(np.uint8)
            scores = score_volume(pred, gt)
            collectors[name].append(scores)
            case_rows.append({"subject": subject, "model": name, **scores})
        et_pred = load_volume(ET_MODEL_DIR / f"{subject}.nii.gz").astype(np.uint8)
        et_scores = {name: float("nan") for name in METRIC_ORDER}
        et_scores["ET"] = dice_binary(et_pred > 0, gt == 1)
        collectors["ET-only"].append(et_scores)
        case_rows.append({"subject": subject, "model": "ET-only", **et_scores})
        ensemble = load_volume(ENSEMBLE_DIR / f"{subject}.nii.gz").astype(np.uint8)
        ens_scores = score_volume(ensemble, gt)
        collectors["Class ensemble"].append(ens_scores)
        case_rows.append({"subject": subject, "model": "Class ensemble", **ens_scores})

    summary = {}
    for name, rows in collectors.items():
        if name == "ET-only":
            summary[name] = {"ET": float(np.mean([row["ET"] for row in rows]))}
        else:
            summary[name] = mean_scores(rows)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with (OUTPUT_DIR / "dsc_per_case.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["subject", "model", *METRIC_ORDER])
        writer.writeheader()
        writer.writerows(case_rows)
    with (OUTPUT_DIR / "dsc_summary.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["model", *METRIC_ORDER])
        for name, scores in summary.items():
            writer.writerow([name, *[f"{scores.get(metric, float('nan')):.4f}" for metric in METRIC_ORDER]])
    return summary


def load_summary() -> dict[str, dict[str, float]]:
    path = OUTPUT_DIR / "dsc_summary.csv"
    if not path.exists():
        return compute_all_scores(val_subjects())
    summary: dict[str, dict[str, float]] = {}
    with path.open() as handle:
        for row in csv.DictReader(handle):
            summary[row["model"]] = {
                metric: float(row[metric]) if row[metric] not in {"", "nan"} else float("nan")
                for metric in METRIC_ORDER
            }
    return summary


def case_dsc(subject: str, model: str) -> dict[str, float]:
    path = OUTPUT_DIR / "dsc_per_case.csv"
    with path.open() as handle:
        for row in csv.DictReader(handle):
            if row["subject"] == subject and row["model"] == model:
                return {
                    metric: float(row[metric]) if row[metric] not in {"", "nan"} else float("nan")
                    for metric in METRIC_ORDER
                }
    raise KeyError(f"Missing DSC for {subject} / {model}")


def show_image(ax, image, vmin, vmax, title: str | None = None) -> None:
    ax.imshow(image, cmap="gray", origin="upper", vmin=vmin, vmax=vmax)
    add_markers(ax, "axial")
    if title:
        ax.set_title(title, fontsize=FONT, pad=4)
    ax.axis("off")


def add_class_legend(fig, y: float) -> None:
    handles = [
        Patch(facecolor=CLASS_COLORS[label], edgecolor="black", label=name)
        for label, name in ((1, "ET"), (2, "NET"), (3, "CC"), (4, "ED"))
    ]
    fig.legend(handles=handles, loc="upper center", ncol=4, frameon=False, bbox_to_anchor=(0.5, y), fontsize=FONT)


def make_figure_1() -> Path:
    subject = EXAMPLE_SUBJECT
    volumes = {
        name: load_volume(IMAGE_DIR / f"{subject}_{suffix}.nii.gz").astype(np.float32)
        for name, suffix in SEQUENCES
    }
    ensemble = load_volume(ENSEMBLE_DIR / f"{subject}.nii.gz").astype(np.uint8)
    synthseg = load_volume(SYNTHSEG_DIR / f"{subject}_synthseg.nii.gz").astype(np.int32)
    axial = largest_slice(ensemble > 0, 2)
    t1n = extract_plane(volumes["T1n"], "axial", axial)
    t1c = extract_plane(volumes["T1c"], "axial", axial)
    t2w = extract_plane(volumes["T2w"], "axial", axial)
    flair = extract_plane(volumes["T2-FLAIR"], "axial", axial)
    ens_plane = extract_plane(ensemble, "axial", axial)
    seg_plane = extract_plane(synthseg, "axial", axial)
    t1n, t1c, t2w, flair, ens_plane, seg_plane = crop_planes(
        [t1n, t1c, t2w, flair, ens_plane, seg_plane]
    )

    model_planes = []
    for name, folder in FOUR_CLASS_MODELS:
        pred = load_volume(folder / f"{subject}.nii.gz").astype(np.uint8)
        model_planes.append((name, extract_plane(pred, "axial", axial)))
    et_pred = load_volume(ET_MODEL_DIR / f"{subject}.nii.gz").astype(np.uint8)
    et_plane = extract_plane(et_pred, "axial", axial)
    cropped_models = crop_planes([t1c, *[plane for _, plane in model_planes], et_plane, ens_plane])
    t1c_model = cropped_models[0]
    model_planes = [(name, cropped_models[i + 1]) for i, (name, _) in enumerate(model_planes)]
    et_plane = cropped_models[-2]
    ens_model = cropped_models[-1]

    summary = json.loads((GEMINI_DIR / subject / "prepared" / "case_summary.json").read_text())
    volumes_json = summary["tumor_component_summary"]
    top_wt = summary["top_anatomical_overlaps_from_csv"]["WT"][:3]
    json_lines = [
        "{",
        f'  "subject_id": "{subject}",',
        '  "tumor_component_summary": {',
        *[
            f'    "{name}": {{"volume_ml": {volumes_json[name]["volume_ml"]:.3f}}},'
            for name in METRIC_ORDER
        ],
        "  },",
        '  "top_wt_overlaps": [',
        *[
            f'    {{"region": "{row["anatomy_label_name"]}", "overlap_ml": {float(row["overlap_volume_ml"]):.3f}}},'
            for row in top_wt
        ],
        "  ]",
        "}",
    ]
    report_png = GEMINI_DIR / subject / "generated" / f"{subject}_report_compact.png"
    report_image = np.asarray(Image.open(report_png).convert("RGB"))

    fig = plt.figure(figsize=(15.8, 13.6), dpi=DPI)
    fig.suptitle(
        f"Figure 1. Workflow from four MRI modalities to the named report, {subject}",
        fontsize=FONT + 2,
        fontweight="bold",
        y=0.985,
    )
    gs = fig.add_gridspec(
        4,
        6,
        height_ratios=[1.0, 1.05, 1.05, 1.70],
        hspace=0.28,
        wspace=0.08,
        top=0.94,
        bottom=0.04,
        left=0.04,
        right=0.98,
    )

    modality_axes = [fig.add_subplot(gs[0, i]) for i in range(4)]
    for ax, image, (name, _) in zip(modality_axes, [t1n, t1c, t2w, flair], SEQUENCES):
        vmin, vmax = robust_window(image)
        show_image(ax, image, vmin, vmax, name)
    ax_note = fig.add_subplot(gs[0, 4:])
    ax_note.axis("off")
    ax_note.text(
        0.0,
        0.55,
        "Four co-registered MRI sequences\nare the segmentation input.",
        fontsize=FONT,
        va="center",
    )

    t1c_vmin, t1c_vmax = robust_window(t1c_model)
    for index, (name, plane) in enumerate(model_planes):
        ax = fig.add_subplot(gs[1, index])
        show_image(ax, t1c_model, t1c_vmin, t1c_vmax, name)
        ax.imshow(overlay_rgba(plane), origin="upper")
    ax_et = fig.add_subplot(gs[1, 4])
    show_image(ax_et, t1c_model, t1c_vmin, t1c_vmax, "ET-only model")
    ax_et.imshow(overlay_rgba(et_plane, binary=True), origin="upper")
    ax_ens = fig.add_subplot(gs[1, 5])
    show_image(ax_ens, t1c_model, t1c_vmin, t1c_vmax, "Class ensemble")
    ax_ens.imshow(overlay_rgba(ens_model), origin="upper")

    ax_t1n = fig.add_subplot(gs[2, 0])
    t1n_vmin, t1n_vmax = robust_window(t1n)
    show_image(ax_t1n, t1n, t1n_vmin, t1n_vmax, "T1n")
    ax_parc = fig.add_subplot(gs[2, 1])
    show_image(ax_parc, t1n, t1n_vmin, t1n_vmax, "SynthSeg parcellation")
    parc = np.ma.masked_where(seg_plane == 0, seg_plane)
    ax_parc.imshow(parc, cmap=ListedColormap(plt.cm.nipy_spectral(np.linspace(0.1, 0.9, 256))), origin="upper", alpha=0.45)
    ax_mask = fig.add_subplot(gs[2, 2])
    show_image(ax_mask, t1c, t1c_vmin, t1c_vmax, "Final tumor mask")
    ax_mask.imshow(overlay_rgba(ens_plane), origin="upper")
    ax_json = fig.add_subplot(gs[2, 3:])
    ax_json.axis("off")
    ax_json.set_xlim(0, 1)
    ax_json.set_ylim(0, 1)
    ax_json.set_title("JSON case construction", fontsize=FONT, pad=4)
    ax_json.text(
        0.02,
        0.96,
        "\n".join(json_lines),
        va="top",
        ha="left",
        family="monospace",
        fontsize=8,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#f7f7f7", edgecolor="#8a8a8a"),
        clip_on=False,
    )

    report_crop = report_image[: min(report_image.shape[0], 1480), :, :]
    ax_report = fig.add_subplot(gs[3, :])
    ax_report.imshow(report_crop)
    ax_report.set_title(f"Named report excerpt, {subject}", fontsize=FONT, pad=4)
    ax_report.axis("off")

    path = OUTPUT_DIR / "Figure1_workflow.png"
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def figure2_panels(
    subject: str,
    include_ground_truth: bool = False,
) -> tuple[np.ndarray, list[tuple[str, np.ndarray | None, dict[str, float] | None]], int]:
    t1c = load_volume(IMAGE_DIR / f"{subject}_0001.nii.gz").astype(np.float32)
    gt = load_volume(LABEL_DIR / f"{subject}.nii.gz").astype(np.uint8)
    axial = largest_slice(gt > 0, 2)
    image = extract_plane(t1c, "axial", axial)
    panels: list[tuple[str, np.ndarray | None, dict[str, float] | None]] = [("Original T1c", None, None)]
    planes = [image]
    if include_ground_truth:
        gt_plane = extract_plane(gt, "axial", axial)
        panels.append(("Ground truth", gt_plane, None))
        planes.append(gt_plane)
    for name, folder in FOUR_CLASS_MODELS:
        pred = load_volume(folder / f"{subject}.nii.gz").astype(np.uint8)
        plane = extract_plane(pred, "axial", axial)
        panels.append((name, plane, case_dsc(subject, name)))
        planes.append(plane)
    ensemble = load_volume(ENSEMBLE_DIR / f"{subject}.nii.gz").astype(np.uint8)
    ens_plane = extract_plane(ensemble, "axial", axial)
    panels.append(("Class ensemble", ens_plane, case_dsc(subject, "Class ensemble")))
    planes.append(ens_plane)
    cropped = crop_planes(planes)
    image = cropped[0]
    panels = [
        (panels[0][0], None, None),
        *[(panels[i][0], cropped[i], panels[i][2]) for i in range(1, len(panels))],
    ]
    return image, panels, axial


def draw_figure2(
    subjects: list[str],
    summary: dict[str, dict[str, float]],
    path: Path,
    title: str,
    include_ground_truth: bool = False,
) -> Path:
    n_rows = len(subjects)
    n_cols = 7 if include_ground_truth else 6
    fig = plt.figure(figsize=(2.15 * n_cols + 1.2, 3.35 * n_rows + 3.0), dpi=DPI)
    fig.suptitle(title, fontsize=FONT + 2, fontweight="bold", y=0.985)
    gs = fig.add_gridspec(
        n_rows + 2,
        n_cols,
        height_ratios=[0.08] + [1.0] * n_rows + [0.72],
        hspace=0.22,
        wspace=0.06,
        top=0.93,
        bottom=0.05,
        left=0.07,
        right=0.98,
    )

    legend_ax = fig.add_subplot(gs[0, :])
    legend_ax.axis("off")
    handles = [
        Patch(facecolor=CLASS_COLORS[label], edgecolor="black", label=name)
        for label, name in ((1, "ET"), (2, "NET"), (3, "CC"), (4, "ED"))
    ]
    legend_ax.legend(handles=handles, loc="center", ncol=4, frameon=False, fontsize=FONT)

    for row, subject in enumerate(subjects):
        image, panels, axial = figure2_panels(subject, include_ground_truth=include_ground_truth)
        vmin, vmax = robust_window(image)
        for col, (name, mask, scores) in enumerate(panels):
            ax = fig.add_subplot(gs[row + 1, col])
            if scores is None:
                panel_title = f"{name}\nslice {axial}" if col == 0 else name
            else:
                panel_title = (
                    f"{name}\nWT {scores['WT']:.3f} | "
                    f"mean {np.mean([scores[k] for k in ('ET', 'NET', 'CC', 'ED')]):.3f}"
                )
            show_image(ax, image, vmin, vmax, panel_title)
            if mask is not None:
                ax.imshow(overlay_rgba(mask), origin="upper")
            if col == 0:
                ax.set_ylabel(subject, fontsize=FONT, fontweight="bold")
                ax.axis("on")
                ax.set_xticks([])
                ax.set_yticks([])
                for spine in ax.spines.values():
                    spine.set_visible(False)

    ax_table = fig.add_subplot(gs[n_rows + 1, :])
    ax_table.axis("off")
    columns = ["Model", "ET", "NET", "CC", "ED", "TC", "WT"]
    rows = []
    for name, _ in FOUR_CLASS_MODELS:
        rows.append([name, *[f"{summary[name][metric]:.3f}" for metric in METRIC_ORDER]])
    rows.append(["Class ensemble", *[f"{summary['Class ensemble'][metric]:.3f}" for metric in METRIC_ORDER]])
    table = ax_table.table(cellText=rows, colLabels=columns, loc="center", cellLoc="center")
    style_table(table)
    table.scale(1.0, 1.35)
    ax_table.set_title("Mean DSC on the 52 validation subjects", fontsize=FONT, pad=4)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def make_figure_2(summary: dict[str, dict[str, float]]) -> Path:
    subjects = FIGURE2_SUBJECTS
    title = "Figure 2. Four-class model comparison on " + " and ".join(subjects)
    return draw_figure2(subjects, summary, OUTPUT_DIR / "Figure2_model_comparison.png", title)


def figure3_panels(
    subject: str,
    include_ground_truth: bool = False,
) -> tuple[np.ndarray, list[tuple[str, np.ndarray | None, float | None]], int]:
    t1c = load_volume(IMAGE_DIR / f"{subject}_0001.nii.gz").astype(np.float32)
    gt = load_volume(LABEL_DIR / f"{subject}.nii.gz").astype(np.uint8)
    axial = largest_slice(gt == 1, 2) if np.any(gt == 1) else largest_slice(gt > 0, 2)
    image = extract_plane(t1c, "axial", axial)
    panels: list[tuple[str, np.ndarray | None, float | None]] = [("Original T1c", None, None)]
    planes = [image]
    if include_ground_truth:
        gt_plane = extract_plane((gt == 1).astype(np.uint8), "axial", axial)
        panels.append(("Ground truth", gt_plane, None))
        planes.append(gt_plane)
    for name, folder in FOUR_CLASS_MODELS:
        pred = load_volume(folder / f"{subject}.nii.gz").astype(np.uint8)
        plane = extract_plane((pred == 1).astype(np.uint8), "axial", axial)
        panels.append((name, plane, case_dsc(subject, name)["ET"]))
        planes.append(plane)
    et_pred = load_volume(ET_MODEL_DIR / f"{subject}.nii.gz").astype(np.uint8)
    et_plane = extract_plane((et_pred > 0).astype(np.uint8), "axial", axial)
    panels.append(("ET-only model", et_plane, case_dsc(subject, "ET-only")["ET"]))
    planes.append(et_plane)
    cropped = crop_planes(planes)
    image = cropped[0]
    panels = [
        (panels[0][0], None, None),
        *[(panels[i][0], cropped[i], panels[i][2]) for i in range(1, len(panels))],
    ]
    return image, panels, axial


def draw_figure3(
    subjects: list[str],
    summary: dict[str, dict[str, float]],
    path: Path,
    title: str,
    include_ground_truth: bool = False,
) -> Path:
    n_rows = len(subjects)
    n_cols = 7 if include_ground_truth else 6
    fig = plt.figure(figsize=(2.15 * n_cols + 1.2, 3.15 * n_rows + 2.6), dpi=DPI)
    fig.suptitle(title, fontsize=FONT + 2, fontweight="bold", y=0.985)
    gs = fig.add_gridspec(
        n_rows + 1,
        n_cols,
        height_ratios=[1.0] * n_rows + [0.78],
        hspace=0.22,
        wspace=0.06,
        top=0.86 if n_rows == 1 else 0.92,
        bottom=0.05,
        left=0.07,
        right=0.98,
    )

    for row, subject in enumerate(subjects):
        image, panels, axial = figure3_panels(subject, include_ground_truth=include_ground_truth)
        vmin, vmax = robust_window(image)
        for col, (name, mask, score) in enumerate(panels):
            ax = fig.add_subplot(gs[row, col])
            if score is None:
                panel_title = f"{name}\nslice {axial}" if col == 0 else name
            else:
                panel_title = f"{name}\nET DSC {score:.3f}"
            show_image(ax, image, vmin, vmax, panel_title)
            if mask is not None:
                ax.imshow(overlay_rgba(mask, binary=True), origin="upper")
            if col == 0:
                ax.set_ylabel(subject, fontsize=FONT, fontweight="bold")
                ax.axis("on")
                ax.set_xticks([])
                ax.set_yticks([])
                for spine in ax.spines.values():
                    spine.set_visible(False)

    ax_table = fig.add_subplot(gs[n_rows, :])
    ax_table.axis("off")
    columns = ["Model", "Mean ET DSC", "Role in the class ensemble"]
    rows = [
        ["nnU-Net", f"{summary['nnU-Net']['ET']:.3f}", "Not used for ET"],
        ["ResEncUNet-L", f"{summary['ResEncUNet-L']['ET']:.3f}", "Not used for ET"],
        ["Primus V2S", f"{summary['Primus V2S']['ET']:.3f}", "Not used for ET"],
        ["Primus V3S", f"{summary['Primus V3S']['ET']:.3f}", "Not used for ET"],
        ["ET-only model", f"{summary['ET-only']['ET']:.3f}", "Sole ET source"],
        ["Class ensemble", f"{summary['Class ensemble']['ET']:.3f}", "ET copied from the ET-only model"],
    ]
    table = ax_table.table(cellText=rows, colLabels=columns, loc="center", cellLoc="center", colWidths=[0.22, 0.18, 0.42])
    style_table(table)
    table.scale(1.0, 1.35)
    ax_table.set_title("Mean ET DSC on the 52 validation subjects", fontsize=FONT, pad=4)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def make_figure_3(summary: dict[str, dict[str, float]]) -> Path:
    subjects = FIGURE3_SUBJECTS
    title = "Figure 3. Enhancing-tumor comparison on " + ", ".join(subjects)
    return draw_figure3(subjects, summary, OUTPUT_DIR / "Figure3_et_comparison.png", title)


def subject_figure_subjects() -> list[str]:
    return val_subjects()[:15]


def make_subject_figures(summary: dict[str, dict[str, float]]) -> list[Path]:
    FIGURE2_SUBJECT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE3_SUBJECT_DIR.mkdir(parents=True, exist_ok=True)
    paths = []
    for subject in subject_figure_subjects():
        fig2 = FIGURE2_SUBJECT_DIR / f"{subject}_Figure2_model_comparison.png"
        fig3 = FIGURE3_SUBJECT_DIR / f"{subject}_Figure3_et_comparison.png"
        draw_figure2(
            [subject],
            summary,
            fig2,
            f"Figure 2. Four-class model comparison, {subject}",
            include_ground_truth=True,
        )
        draw_figure3(
            [subject],
            summary,
            fig3,
            f"Figure 3. Enhancing-tumor comparison, {subject}",
            include_ground_truth=True,
        )
        paths.extend([fig2, fig3])
    return paths


def write_plan() -> None:
    text = """# Publication figures

These figures are the manuscript set.

1. `Figure1_workflow.png` — pictorial workflow for BraTSPED_00029: four MRI modalities, four-class models, ET-only model, class ensemble, SynthSeg parcellation, JSON case construction, and the named report excerpt.
2. `Figure2_model_comparison.png` — two report-subject rows. The first column is the original T1c image. Remaining columns are the four four-class models and the class ensemble.
3. `Figure3_et_comparison.png` — three report-subject rows. The first column is the original T1c image. Remaining columns are the four four-class models and the ET-only model.
4. Per-subject check figures are in `subjects/Figure2/` and `subjects/Figure3/`, named with the subject ID and figure name. These are generated for the first 15 validation subjects in `VAL.TXT`. In those subject figures, column 1 is the original T1c image and column 2 is the ground-truth overlay. Figure 2 then shows the four four-class models and the class ensemble. Figure 3 then shows the four four-class models and the ET-only model.

Figure 4 is not regenerated here. The anatomy figures already exist in `brain_tumor_reporting/outputs/visualization`.

DSC values are computed against `labelsTr` for the 52 validation subjects in `VAL.TXT`. Both-empty classes receive DSC 1.0.

BraTSPED_00002 has a named report but no fold-2 model predictions, so it is not included in the subject check figures.

After updating predictions or the ensemble rule, recompute DSC and regenerate the subject check figures with:

```bash
python nnunet_autorapno/15_make_publication_figures.py --recompute-scores --subject-figures
```
"""
    (OUTPUT_DIR / "FIGURE_PLAN.md").write_text(text)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create manuscript figures and subject check figures.")
    parser.add_argument(
        "--subject-figures",
        action="store_true",
        help="Regenerate only the per-subject Figure 2 and Figure 3 check figures.",
    )
    parser.add_argument(
        "--manuscript",
        action="store_true",
        help="Regenerate only the manuscript Figure 1, Figure 2, and Figure 3 files.",
    )
    parser.add_argument(
        "--recompute-scores",
        action="store_true",
        help="Recompute DSC from the current predictions, ensembles, and labelsTr.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    subjects = val_subjects()
    if len(subjects) != 52:
        raise SystemExit(f"Expected 52 validation subjects, found {len(subjects)}")
    scores_missing = not (OUTPUT_DIR / "dsc_summary.csv").exists() or not (OUTPUT_DIR / "dsc_per_case.csv").exists()
    if args.recompute_scores or scores_missing:
        summary = compute_all_scores(subjects)
    else:
        summary = load_summary()

    generate_manuscript = args.manuscript or not args.subject_figures
    generate_subjects = args.subject_figures or not args.manuscript
    paths: list[Path] = []
    if generate_manuscript:
        paths.extend([make_figure_1(), make_figure_2(summary), make_figure_3(summary)])
    if generate_subjects:
        paths.extend(make_subject_figures(summary))
    write_plan()
    for path in paths:
        print(path)
    print(f"Wrote publication figures to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
