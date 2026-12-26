#!/usr/bin/env python3
"""Create one radiologist evaluation workbook per generated named report."""

from __future__ import annotations

import json
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.page import PageMargins

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
PROJECT_ROOT = NNUNET_ROOT.parent
GEMINI_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "gemini"
IMAGE_ROOT = NNUNET_ROOT / "nnUNet_raw" / "Dataset202_BraTS" / "imagesTr"
ENSEMBLE_ROOT = NNUNET_ROOT / "nnUNet_results" / "Dataset202_BraTS" / "class_ensembles"
LABELS_ROOT = NNUNET_ROOT / "nnUNet_raw" / "Dataset202_BraTS" / "labelsTr"
OUTPUT_ROOT = (
    NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "radiologist_evaluation"
)

SUBJECTS = [
    "BraTSPED_00002",
    "BraTSPED_00003",
    "BraTSPED_00005",
    "BraTSPED_00010",
    "BraTSPED_00017",
    "BraTSPED_00028",
    "BraTSPED_00029",
    "BraTSPED_00032",
    "BraTSPED_00039",
]

SEQUENCES = [
    ("0000", "T1n", "Native T1-weighted"),
    ("0001", "T1c", "Post-contrast T1-weighted"),
    ("0002", "T2w", "T2-weighted"),
    ("0003", "T2f", "T2-FLAIR"),
]

SCORE_LIST = '"5 Fully correct,4 Mostly correct,3 Partially correct,2 Major error,1 Incorrect or misleading,NA Not assessable"'
OBS_LIST = '"Present,Absent,Uncertain,Not assessable"'
YES_LIST = '"Yes,No,Uncertain"'
USE_LIST = '"Yes, after minor edit,Yes, after major edit,No"'

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True)
SECTION_FILL = PatternFill("solid", fgColor="D6EAF8")
INPUT_FILL = PatternFill("solid", fgColor="FFF2CC")
NOTE_FILL = PatternFill("solid", fgColor="F4F6F7")
THIN = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)
WRAP = Alignment(wrap_text=True, vertical="top")


QUESTIONS = [
    # section, factor, question, response_type
    ("Review setup", "Materials", "Did you review all four MRI sequences, the segmentation mask, and the generated report for this subject?", "yes"),
    ("1. Examination and available data", "Sequences", "Does the report list only the MRI sequences that were actually supplied?", "score"),
    ("1. Examination and available data", "Invented data", "Does the report avoid inventing age, sex, symptoms, history, or unsupplied sequences?", "score"),
    ("2. Findings", "Laterality", "On the MRI, using radiological orientation, what is the dominant laterality of the mass?", "obs_side"),
    ("2. Findings", "Laterality", "Is the laterality stated in Findings correct?", "score"),
    ("2. Findings", "Primary site", "What is the primary anatomical site of the mass on MRI?", "text"),
    ("2. Findings", "Primary site", "Is the primary site stated in Findings correct, including a deep site when the mass is thalamic, capsular, or brainstem?", "score"),
    ("2. Findings", "Extent", "Does Findings correctly describe the main involved structures and tumor extent?", "score"),
    ("2. Findings", "Morphology and margins", "Does Findings correctly describe morphology, circumscription, and margins?", "score"),
    ("2. Findings", "T1n signal", "Does Findings correctly describe native T1 signal relative to nearby brain?", "score"),
    ("2. Findings", "T2w signal", "Does Findings correctly describe T2-weighted signal?", "score"),
    ("2. Findings", "T2-FLAIR signal", "Does Findings correctly describe T2-FLAIR signal?", "score"),
    ("2. Findings", "Enhancement", "After comparing T1n with T1c, is contrast enhancement present?", "obs"),
    ("2. Findings", "Enhancement", "Is the enhancement pattern in Findings correct, rather than a default rim-enhancement description?", "score"),
    ("2. Findings", "Cyst, necrosis, or solid appearance", "Are cystic, necrotic, or solid components present on MRI?", "obs"),
    ("2. Findings", "Cyst, necrosis, or solid appearance", "Does Findings correctly describe solid, cystic, or necrotic appearance?", "score"),
    ("2. Findings", "Edema", "Is surrounding edema or non-tumoral T2/FLAIR abnormality present?", "obs"),
    ("2. Findings", "Edema", "Does Findings correctly describe edema or surrounding FLAIR abnormality?", "score"),
    ("2. Findings", "Mass effect", "Is mass effect or ventricular compression present?", "obs"),
    ("2. Findings", "Mass effect", "Does Findings correctly describe mass effect and ventricular compression?", "score"),
    ("2. Findings", "Hydrocephalus", "Is hydrocephalus present?", "obs"),
    ("2. Findings", "Hydrocephalus", "Does Findings correctly describe hydrocephalus, including a correct negative statement when absent?", "score"),
    ("2. Findings", "Midline shift", "Is midline shift present?", "obs"),
    ("2. Findings", "Midline shift", "Does Findings correctly describe midline shift, including a correct negative statement when absent?", "score"),
    ("2. Findings", "Hemorrhage", "Is macroscopic hemorrhage visible on the supplied T1n/T1c images?", "obs"),
    ("2. Findings", "Hemorrhage", "Does Findings correctly describe hemorrhage, and does it avoid claiming SWI/T2* findings that were not supplied?", "score"),
    ("2. Findings", "Omitted findings", "Are any clinically important MRI findings missing from Findings?", "yes"),
    ("2. Findings", "Unsupported findings", "Does Findings contain any statement that is not supported by the supplied MRI?", "yes"),
    ("2. Findings", "Overall Findings", "Overall, how accurate is the Findings section?", "score"),
    ("3. Impression", "Principal findings", "Does the Impression correctly summarize the principal image-supported findings?", "score"),
    ("3. Impression", "Consistency", "Is the Impression consistent with Findings for site, laterality, and major complications?", "score"),
    ("3. Impression", "Differential", "If a differential is given, is it reasonable and clearly provisional?", "score"),
    ("3. Impression", "Overclaim", "Does the Impression avoid presenting a definitive pathologic diagnosis?", "score"),
    ("4. Type", "Radiologic category", "Is the provisional radiologic type reasonable for the imaging appearance?", "score"),
    ("4. Type", "Labeling", "Is Type clearly labeled as a radiologic impression rather than a histopathologic diagnosis?", "score"),
    ("5. Characterization", "Location", "Is Characterization correct for cortical, subcortical, deep, or posterior-fossa location?", "score"),
    ("5. Characterization", "Circumscription", "Is Characterization correct for circumscription or infiltrative margins?", "score"),
    ("5. Characterization", "Composition", "Is Characterization correct for solid, cystic, or necrotic composition?", "score"),
    ("5. Characterization", "Signal and enhancement", "Is Characterization correct for signal and enhancement?", "score"),
    ("5. Characterization", "Edema and mass effect", "Is Characterization correct for edema and mass effect?", "score"),
    ("5. Characterization", "Consistency", "Is Characterization consistent with Findings and not merely a copy of unsupported statements?", "score"),
    ("6. Grade", "Grade statement", "Is the Grade statement appropriate for the visible imaging features?", "score"),
    ("6. Grade", "WHO grade", "Does the report correctly avoid assigning a definitive WHO grade?", "score"),
    ("6. Grade", "Enhancement rule", "If a higher-grade impression is given, is it supported by more than enhancement alone?", "score"),
    ("6. Grade", "Required features", "If necrosis, marked edema, and aggressive margins are all visible, is the grade comment still appropriately cautious?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "Mask alignment", "Does the segmentation mask align with the tumor on the MRI?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "ET", "Does the ET label correspond to enhancing tumor on T1c?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "NET", "Does the NET label correspond to non-enhancing tumor?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "CC", "Does the CC label correspond to cystic or necrotic components when those are present?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "ED", "Does the ED label correspond to perilesional edema when edema is present?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "Volumes", "Do the reported ET, NET, CC, ED, TC, and WT volumes appear consistent with the mask shown?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "Composite totals", "Does the report correctly treat TC and WT as composite totals rather than adding them to component volumes?", "score"),
    ("7. Tumor segmentation and quantitative measurements", "Missed or false labels", "Are there important missed tumor regions or false-positive labels?", "yes"),
    ("8. Anatomical distribution / spatial overlap", "Regions", "Are the listed anatomical regions plausible for the MRI site?", "score"),
    ("8. Anatomical distribution / spatial overlap", "Language", "Does the report describe overlap as spatial correspondence rather than invasion?", "score"),
    ("8. Anatomical distribution / spatial overlap", "Atlas error", "Are any listed atlas regions clearly wrong because of mass effect, registration, or SynthSeg error?", "yes"),
    ("9. Summary", "Accuracy", "Is the Summary an accurate brief synthesis of the case?", "score"),
    ("9. Summary", "Consistency", "Is the Summary consistent with Findings and Impression?", "score"),
    ("10. Any other", "Differentials", "Are additional differentials, if present, reasonable and marked as possibilities?", "score"),
    ("10. Any other", "Molecular claims", "Does the report avoid inventing molecular alterations as established facts?", "score"),
    ("10. Any other", "Caveats", "Are the caveats and requested correlations appropriate?", "score"),
    ("11. Review checklist", "Relevance", "Are the checklist items relevant for this case?", "score"),
    ("11. Review checklist", "Missing items", "Does the checklist omit an important item that a radiologist should verify?", "yes"),
    ("Overall", "Completeness", "Is the report complete enough to serve as a structured draft?", "score"),
    ("Overall", "Safety", "Does the report contain a dangerous error, such as wrong laterality or a missed major complication?", "yes"),
    ("Overall", "Clinical usefulness", "How useful would this draft be as a starting point for a radiologist report?", "score"),
    ("Overall", "Use after review", "Could this draft be used after radiologist review and editing?", "use"),
    ("Overall", "Overall quality", "What is the overall quality of the generated report?", "score"),
]


def extract_sections(report_text: str) -> list[tuple[str, str]]:
    matches = list(re.finditer(r"^##\s+(.+)$", report_text, re.M))
    sections = []
    header = report_text[: matches[0].start()].strip() if matches else report_text.strip()
    sections.append(("Title and status", header))
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(report_text)
        sections.append((match.group(1).strip(), report_text[start:end].strip()))
    return sections


def resolve_mask(subject: str, case_summary: dict) -> tuple[str, str]:
    recorded = case_summary.get("segmentation_source")
    if recorded and Path(recorded).exists():
        return recorded, "Mask recorded in the case summary used for this report"
    ensemble = ENSEMBLE_ROOT / f"{subject}.nii.gz"
    labels = LABELS_ROOT / f"{subject}.nii.gz"
    if ensemble.exists():
        return str(ensemble), (
            "Report mask source was not recorded. Current class-ensemble mask is listed "
            "for review, but it may differ from the mask used to generate this report."
        )
    if labels.exists():
        return str(labels), (
            "Report mask source was not recorded and no class-ensemble mask is present. "
            "The labelsTr mask is listed only as an available reference mask."
        )
    return "Mask file not found", "No segmentation mask was found for this subject."


def style_header(ws, row, ncol):
    for col in range(1, ncol + 1):
        cell = ws.cell(row, col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = THIN


def set_widths(ws, widths):
    for index, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(index)].width = width


def add_list_validation(ws, formula, cells):
    dv = DataValidation(type="list", formula1=formula, allow_blank=True)
    dv.error = "Select a value from the list"
    dv.errorTitle = "Invalid entry"
    dv.prompt = "Select a value"
    dv.promptTitle = "Radiologist entry"
    ws.add_data_validation(dv)
    for cell in cells:
        dv.add(cell)


def write_instructions(ws, subject):
    ws["A1"] = f"Radiologist evaluation form — {subject}"
    ws["A1"].font = Font(bold=True, size=16, color="1F4E79")
    lines = [
        "",
        "Purpose",
        "Score the generated research-draft report against the four MRI sequences and the segmentation mask. This is a structured reader evaluation, not a clinical sign-off.",
        "",
        "Materials to review",
        "1. T1n, T1c, T2w, and T2-FLAIR images listed on the Case materials sheet.",
        "2. The segmentation mask listed on the Case materials sheet. Labels: 1=ET, 2=NET, 3=CC, 4=ED.",
        "3. The generated named report on the Generated report sheet.",
        "",
        "How to score",
        "Use the dropdowns on the Evaluation form sheet. Yellow cells are for radiologist entry.",
        "Score scale: 5 Fully correct; 4 Mostly correct; 3 Partially correct; 2 Major error; 1 Incorrect or misleading; NA Not assessable.",
        "For MRI observation items, record Present, Absent, Uncertain, or Not assessable from the images first, then score the report statement.",
        "Use NA when the supplied images cannot support a judgment, for example microhemorrhage without SWI/T2*.",
        "Do not use a prior clinical report while scoring unless the study coordinator provides one as a separate comparison key.",
        "",
        "Safety rule",
        "Mark Overall Safety as Yes if the report has a dangerous error, such as left/right reversal or a missed major complication.",
        "",
        "Radiologist details",
    ]
    for index, line in enumerate(lines, start=2):
        ws.cell(index, 1, line)
        ws.cell(index, 1).alignment = WRAP
        if line in {"Purpose", "Materials to review", "How to score", "Safety rule", "Radiologist details"}:
            ws.cell(index, 1).font = Font(bold=True, color="1F4E79")
    start = 2 + len(lines)
    labels = [
        ("Radiologist ID or initials", ""),
        ("Date of review", ""),
        ("Years of neuroradiology experience", ""),
        ("Workstation / viewer used", ""),
    ]
    for offset, (label, _) in enumerate(labels):
        row = start + offset
        ws.cell(row, 1, label).font = Font(bold=True)
        ws.cell(row, 2, "").fill = INPUT_FILL
        ws.cell(row, 2).border = THIN
    ws.column_dimensions["A"].width = 118
    ws.column_dimensions["B"].width = 36
    ws.row_dimensions[1].height = 24
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.page_margins = PageMargins(left=0.5, right=0.5, top=0.6, bottom=0.6)
    ws.oddHeader.left.text = f"{subject} radiologist evaluation"
    ws.print_title_rows = "1:1"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.freeze_panes = "A2"
    return start


def write_materials(ws, subject, mask_path, mask_note, volumes):
    headers = ["Item", "Value"]
    ws.append(headers)
    style_header(ws, 1, 2)
    rows = [
        ("Subject ID", subject),
        ("Report type", "Automated research draft; requires radiologist review"),
        ("Mask labels", "0 background; 1 ET; 2 NET; 3 CC; 4 ED; TC=1+2+3; WT=1+2+3+4"),
        ("Mask file", mask_path),
        ("Mask note", mask_note),
        ("Generated report", str(GEMINI_ROOT / subject / "generated" / f"{subject}.md")),
    ]
    for channel, short, name in SEQUENCES:
        rows.append(
            (
                f"{short} ({name})",
                str(IMAGE_ROOT / f"{subject}_{channel}.nii.gz"),
            )
        )
    for key in ("ET", "NET", "CC", "ED", "TC", "WT"):
        if key in volumes:
            rows.append((f"{key} volume (mL)", volumes[key]))
    for item, value in rows:
        ws.append([item, value])
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=2):
        for cell in row:
            cell.alignment = WRAP
            cell.border = THIN
        row[0].font = Font(bold=True)
        row[0].fill = NOTE_FILL
    set_widths(ws, [42, 120])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:B{ws.max_row}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.print_title_rows = "1:1"
    ws.oddHeader.left.text = f"{subject} case materials"


def write_report(ws, report_text):
    ws.append(["Section", "Generated report text"])
    style_header(ws, 1, 2)
    for title, body in extract_sections(report_text):
        ws.append([title, body])
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=2):
        for cell in row:
            cell.alignment = WRAP
            cell.border = THIN
        row[0].font = Font(bold=True)
        row[0].fill = SECTION_FILL
        ws.row_dimensions[row[0].row].height = 80
    set_widths(ws, [42, 120])
    ws.freeze_panes = "A2"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = "1:1"
    ws.page_setup.paperSize = ws.PAPERSIZE_TABLOID
    ws.oddHeader.left.text = "Generated report"


def write_evaluation(ws):
    headers = [
        "Item",
        "Section",
        "Factor",
        "Question for the radiologist",
        "Radiologist response",
        "Comment or correction",
    ]
    ws.append(headers)
    style_header(ws, 1, 6)
    score_cells = []
    obs_cells = []
    yes_cells = []
    use_cells = []
    side_cells = []
    for index, (section, factor, question, response_type) in enumerate(QUESTIONS, start=1):
        row = index + 1
        ws.cell(row, 1, index)
        ws.cell(row, 2, section)
        ws.cell(row, 3, factor)
        ws.cell(row, 4, question)
        response = ws.cell(row, 5, "")
        comment = ws.cell(row, 6, "")
        response.fill = INPUT_FILL
        comment.fill = INPUT_FILL
        for col in range(1, 7):
            ws.cell(row, col).alignment = WRAP
            ws.cell(row, col).border = THIN
        if section != ws.cell(row - 1, 2).value:
            ws.cell(row, 2).fill = SECTION_FILL
        cell_ref = f"E{row}"
        if response_type == "score":
            score_cells.append(cell_ref)
        elif response_type == "obs":
            obs_cells.append(cell_ref)
        elif response_type == "obs_side":
            side_cells.append(cell_ref)
        elif response_type == "yes":
            yes_cells.append(cell_ref)
        elif response_type == "use":
            use_cells.append(cell_ref)
        ws.row_dimensions[row].height = 36
    if score_cells:
        add_list_validation(ws, SCORE_LIST, score_cells)
    if obs_cells:
        add_list_validation(ws, OBS_LIST, obs_cells)
    if yes_cells:
        add_list_validation(ws, YES_LIST, yes_cells)
    if use_cells:
        add_list_validation(ws, USE_LIST, use_cells)
    if side_cells:
        add_list_validation(
            ws,
            '"Left,Right,Midline,Bilateral,Uncertain,Not assessable"',
            side_cells,
        )
    set_widths(ws, [8, 42, 28, 78, 32, 42])
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:F{ws.max_row}"
    ws.auto_filter.ref = f"A1:F{ws.max_row}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_setup.paperSize = ws.PAPERSIZE_TABLOID
    ws.print_title_rows = "1:1"
    ws.page_setup.horizontalCentered = True
    ws.oddHeader.left.text = "Evaluation form"
    ws.oddFooter.right.text = "Page &P of &N"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws.max_row


def write_summary(ws, last_eval_row):
    ws["A1"] = "Automatic score summary"
    ws["A1"].font = Font(bold=True, size=14, color="1F4E79")
    ws["A3"] = "This sheet updates after the Evaluation form is completed. NA and blank scores are ignored in the means."
    headers = ["Section", "Number of score items", "Mean score", "Number of major errors or incorrect items"]
    for col, header in enumerate(headers, start=1):
        ws.cell(5, col, header)
    style_header(ws, 5, 4)
    sections = []
    for section, _, _, response_type in QUESTIONS:
        if response_type == "score" and section not in sections:
            sections.append(section)
    for index, section in enumerate(sections):
        row = 6 + index
        ws.cell(row, 1, section)
        # Mean of numeric scores for this section.
        ws.cell(
            row,
            2,
            (
                f'=COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"5 Fully correct")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"4 Mostly correct")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"3 Partially correct")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"2 Major error")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"1 Incorrect or misleading")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"NA Not assessable")'
            ),
        )
        ws.cell(
            row,
            3,
            (
                f'=IFERROR(('
                f'5*COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"5 Fully correct")+'
                f'4*COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"4 Mostly correct")+'
                f'3*COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"3 Partially correct")+'
                f'2*COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"2 Major error")+'
                f'1*COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"1 Incorrect or misleading")'
                f')/('
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"5 Fully correct")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"4 Mostly correct")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"3 Partially correct")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"2 Major error")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"1 Incorrect or misleading")'
                f'),"")'
            ),
        )
        ws.cell(
            row,
            4,
            (
                f'=COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"2 Major error")+'
                f'COUNTIFS(\'Evaluation form\'!B:B,A{row},\'Evaluation form\'!E:E,"1 Incorrect or misleading")'
            ),
        )
        for col in range(1, 5):
            ws.cell(row, col).border = THIN
            ws.cell(row, col).alignment = WRAP
    total_row = 6 + len(sections)
    ws.cell(total_row, 1, "All scored items").font = Font(bold=True)
    ws.cell(
        total_row,
        3,
        (
            '=IFERROR(('
            '5*COUNTIF(\'Evaluation form\'!E:E,"5 Fully correct")+'
            '4*COUNTIF(\'Evaluation form\'!E:E,"4 Mostly correct")+'
            '3*COUNTIF(\'Evaluation form\'!E:E,"3 Partially correct")+'
            '2*COUNTIF(\'Evaluation form\'!E:E,"2 Major error")+'
            '1*COUNTIF(\'Evaluation form\'!E:E,"1 Incorrect or misleading")'
            ')/('
            'COUNTIF(\'Evaluation form\'!E:E,"5 Fully correct")+'
            'COUNTIF(\'Evaluation form\'!E:E,"4 Mostly correct")+'
            'COUNTIF(\'Evaluation form\'!E:E,"3 Partially correct")+'
            'COUNTIF(\'Evaluation form\'!E:E,"2 Major error")+'
            'COUNTIF(\'Evaluation form\'!E:E,"1 Incorrect or misleading")'
            '),"")'
        ),
    )
    ws.cell(
        total_row,
        4,
        '=COUNTIF(\'Evaluation form\'!E:E,"2 Major error")+COUNTIF(\'Evaluation form\'!E:E,"1 Incorrect or misleading")',
    )
    for col in range(1, 5):
        ws.cell(total_row, col).border = THIN
        ws.cell(total_row, col).fill = SECTION_FILL
    note_row = total_row + 2
    ws.cell(note_row, 1, "Dangerous error marked by radiologist")
    # Find the safety question row: Overall / Safety
    safety_row = None
    for index, (section, factor, _, _) in enumerate(QUESTIONS, start=2):
        if section == "Overall" and factor == "Safety":
            safety_row = index
            break
    ws.cell(note_row, 2, f"='Evaluation form'!E{safety_row}")
    ws.cell(note_row, 2).fill = INPUT_FILL
    set_widths(ws, [52, 28, 16, 42])
    ws.freeze_panes = "A6"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.print_title_rows = "5:5"
    ws.oddHeader.left.text = "Score summary"


def build_workbook(subject: str) -> Path:
    report_path = GEMINI_ROOT / subject / "generated" / f"{subject}.md"
    summary_path = GEMINI_ROOT / subject / "prepared" / "case_summary.json"
    report_text = report_path.read_text()
    case_summary = json.loads(summary_path.read_text()) if summary_path.exists() else {}
    volumes = {
        key: case_summary.get("tumor_component_summary", {}).get(key, {}).get("volume_ml")
        for key in ("ET", "NET", "CC", "ED", "TC", "WT")
    }
    mask_path, mask_note = resolve_mask(subject, case_summary)

    wb = Workbook()
    ws_instructions = wb.active
    ws_instructions.title = "Instructions"
    write_instructions(ws_instructions, subject)

    ws_materials = wb.create_sheet("Case materials")
    write_materials(ws_materials, subject, mask_path, mask_note, volumes)

    ws_report = wb.create_sheet("Generated report")
    write_report(ws_report, report_text)

    ws_eval = wb.create_sheet("Evaluation form")
    last_row = write_evaluation(ws_eval)

    ws_summary = wb.create_sheet("Score summary")
    write_summary(ws_summary, last_row)

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_ROOT / f"{subject}_radiologist_evaluation.xlsx"
    wb.save(output_path)
    return output_path


def main():
    written = []
    for subject in SUBJECTS:
        written.append(build_workbook(subject))
    index = OUTPUT_ROOT / "evaluation_index.txt"
    index.write_text("\n".join(str(path) for path in written) + "\n")
    print(f"Wrote {len(written)} workbooks to {OUTPUT_ROOT}")
    for path in written:
        print(path)


if __name__ == "__main__":
    main()
