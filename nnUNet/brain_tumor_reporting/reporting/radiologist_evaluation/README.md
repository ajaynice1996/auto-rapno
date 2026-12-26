# Radiologist evaluation package

Each workbook is a reader form for one generated report. Give the radiologist:

1. The four MRI sequences: T1n, T1c, T2w, T2-FLAIR
2. The segmentation mask listed in that workbook
3. The generated report, also copied into the workbook
4. The matching Excel file: `{subject}_radiologist_evaluation.xlsx`

The radiologist should score the generated report against the images and mask. A prior clinical report should not be used during scoring unless it is provided separately as a comparison key.

## Workbook sheets

- **Instructions:** review rules, score scale, and radiologist details
- **Case materials:** subject ID, sequence paths, mask path, and reported volumes
- **Generated report:** the named report text by section
- **Evaluation form:** one question per factor, with dropdowns
- **Score summary:** section means after the form is completed

## Score scale

- 5 Fully correct
- 4 Mostly correct
- 3 Partially correct
- 2 Major error
- 1 Incorrect or misleading
- NA Not assessable

For imaging factors, the radiologist first records what is visible on MRI (`Present`, `Absent`, `Uncertain`, or `Not assessable`), then scores whether the report statement is correct.

## Questions by section

### 1. Examination and available data
- Does the report list only the supplied sequences?
- Does it avoid inventing demographics or unsupplied sequences?

### 2. Findings
Ask separately for laterality, primary site, extent, morphology and margins, T1n signal, T2w signal, T2-FLAIR signal, enhancement after T1n–T1c comparison, cyst/necrosis/solid appearance, edema, mass effect, hydrocephalus, midline shift, and hemorrhage. Also ask whether any important finding was omitted and whether any statement is unsupported.

### 3. Impression
- Does it summarize the principal findings?
- Is it consistent with Findings?
- Is any differential provisional?
- Does it avoid a definitive pathologic diagnosis?

### 4. Type
- Is the radiologic category reasonable?
- Is it labeled as an impression rather than histology?

### 5. Characterization
Score location, circumscription, composition, signal and enhancement, edema and mass effect, and consistency with Findings.

### 6. Grade
- Is the grade statement appropriate?
- Is a definitive WHO grade avoided?
- If a higher-grade impression is given, is it based on more than enhancement alone?

### 7. Tumor segmentation and quantitative measurements
Score mask alignment, ET, NET, CC, ED, volume plausibility, and correct use of TC/WT as composite totals. Ask whether tumor was missed or false labels are present.

### 8. Anatomical distribution / spatial overlap
- Are the listed regions plausible?
- Is overlap described as correspondence rather than invasion?
- Are any atlas labels clearly wrong?

### 9. Summary
Score accuracy and consistency with Findings and Impression.

### 10. Any other
Score differentials, absence of invented molecular claims, and caveats.

### 11. Review checklist
Score relevance and ask whether an important verification item is missing.

### Overall
Score completeness, clinical usefulness, and overall quality. Ask whether the draft could be used after editing, and whether it contains a dangerous error such as wrong laterality or a missed major complication.

## Mask notes

The mask listed in each workbook is the mask recorded for that report when available. BraTSPED_00029, 00032, and 00039 used the class-ensemble masks. Earlier reports used other recorded or unrecorded sources. BraTSPED_00002 currently has no class-ensemble mask in `class_ensembles/`; its workbook lists the available `labelsTr` mask and states that the original report mask source was not recorded.
