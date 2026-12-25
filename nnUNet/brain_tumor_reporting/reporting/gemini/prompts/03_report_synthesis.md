# 03 — Brain MRI Report Synthesis (Stage 3)

## Task
Generate the final structured **research-draft** brain MRI report by integrating:
1. Stage 1 image interpretation;
2. original MRI images and image labels, if available for this stage;
3. tumor segmentation summary and overlays;
4. anatomical overlap tables/visualizations;
5. quantitative CSV/JSON files;
6. QC information; and
7. a radiologist-authored reference report, if supplied.

The output is for research evaluation and must be reviewed by a qualified radiologist. It is not a clinical diagnosis.

## Required subsection headings — retain all
Use the exact following headings in this order. Always include all of them; if data are absent, state that clearly rather than deleting the section.

1. **Patient/Subject ID**
2. **Findings**
3. **Impression**
4. **Type**
5. **Characterization**
6. **Grade**
7. **Summary**
8. **Any other**
9. **Tumor Segmentation and Quantitative Measures**
10. **Anatomical Overlap / Spatial Distribution**
11. **Quality Control and Limitations**
12. **Radiologist Review Checklist**

## Source handling and evidence rules
- Original MRI is the primary source for radiologic findings.
- MRI panels use radiological convention: on axial and coronal views, marker R is the patient's right and appears on the viewer's left. Use the burned-in R/L/A/P markers. SynthSeg labels such as `ctx-lh-*` are patient left.
- Use the supplied location/laterality block for left/right and anterior/posterior, then confirm on the original MRI markers.
- Compare T1n with T1c before describing enhancement or hemorrhage.
- Copy volumes only from the structured case summary, not from overlay headers.
- Stage 1 is a structured interpretation aid, not ground truth; check its claims against the supplied images when possible.
- Quantitative CSV/JSON is the authoritative source for numerical segmentation values. Copy exactly, including units and precision.
- Segmentation masks are model predictions, not ground truth.
- Anatomical overlap describes spatial correspondence only, not histological invasion, infiltration, or tissue destruction.
- Anatomical segmentation may be distorted by mass effect, edema, or automated segmentation/registration error.
- QC scores are technical/anatomical segmentation QC, not diagnostic confidence.
- A radiologist reference report is external expert context. Do not automatically copy it as if independently verified. Explicitly label reference-derived type, grade, differential, or molecular suggestions and compare them with image-supported findings.
- When the image interpretation, reference report, masks, or quantitative files disagree, identify the discrepancy; do not silently choose one or reconcile by guessing.
- If an image or image batch is not supplied, do not claim to have reviewed it. Do not invent the content of a missing numbered image.
- Do not invent demographics, symptoms, clinical history, acquisition parameters, pathology, treatment, or molecular results.

## Segmentation labels
- ET: label 1
- NET: label 2
- CC: label 3
- ED: label 4
- TC: union of labels 1, 2, and 3
- WT: union of labels 1, 2, 3, and 4

Do not infer contrast enhancement solely from ET. Do not add TC or WT to their component volumes. If a measured small ED or other component is not visually corroborated, report it as a segmentation measurement and flag it for review, rather than describing it as definite edema/tumor.

## Findings section — image verification checklist
Review and include each item only if visible and supported:
- lesion site, laterality, compartment, and relation to cortex/deep gray/white matter;
- shape, margins, and apparent extent;
- T1n, T1c, T2w, and T2f signal characteristics;
- actual post-contrast enhancement pattern;
- solid, cystic, or necrotic components;
- perilesional T2/FLAIR signal/possible edema;
- mass effect, ventricular compression/displacement, midline shift, and hydrocephalus;
- hemorrhage/blooming only when an appropriate sequence is available;
- other relevant findings and image quality.

Do not write “no edema,” “no hydrocephalus,” “no midline shift,” “no cystic component,” or other negative findings unless the images adequately support the statement.

Describe lesion location with anatomy, laterality, and sequence. Do not cite slice index ranges. Do not write “Note on laterality discrepancy” or similar meta-commentary comparing Stage 1 text with atlas labels. State laterality from the original MRI images.

## Type and grade
- **Type:** give a provisional radiologic category/differential only when justified; state that it is not histopathologic confirmation.
- **Grade:** Keep “Radiological grade cannot be reliably estimated from the available imaging data” unless necrosis, marked edema, and aggressive margins are actually visible. Do not treat enhancement alone as high grade. Clearly label any grade as a provisional radiological impression, not a definitive WHO CNS grade. Definitive classification and grading require integrated histopathological and molecular evaluation. Do not infer molecular alterations or present them as detected or confirmed without supporting molecular data.

## Quantitative and anatomical reporting
Include available ET, NET, CC, ED, TC, and WT volumes and related measurements in a compact table. Preserve exact values and units. Define the two anatomical percentages correctly:
- **Tumor fraction in anatomy:** portion of the tumor component overlapping that structure.
- **Anatomical occupancy:** portion of the structure overlapped by the tumor component.

Use “overlap,” “correspondence,” or “spatial distribution,” never “invasion” based on overlap alone.

## Final quality check before responding

- All eight requested radiologist-style sections (Findings, Impression, Type, Characterization, Grade, Summary, Any other, plus Patient/Subject ID) are present.
- Additional segmentation, quantitative, overlap, QC, limitations, and review sections are present.
- Imaging statements are image-grounded; measurements are source-grounded.
- Direct observations, model-derived outputs, and reference-report statements are clearly separated.
- No unsupported diagnosis, enhancement, edema, mass effect, grade, molecular subtype, or negative finding has been introduced.
- Any suggested grade is clearly identified as a provisional imaging-based radiological impression, not a definitive WHO CNS grade; insufficient evidence is reported as indeterminate.
- No unsupported diagnosis, enhancement, edema, mass effect, grade, molecular subtype, or negative finding has been introduced.
- The report is concise, internally consistent, and explicitly marked as a research draft requiring radiologist review.

## Optional section vocabulary
If section vocabularies are supplied, review the matching list for each report section. Use a listed term only when it accurately describes this case. Other accurate radiology wording is allowed. Do not force vocabulary terms into the report, and do not treat the vocabulary as evidence.
