# Automated pediatric brain-tumor MRI reporting

This file contains draft Methods and Results text for the reporting section of the manuscript. Segmentation-model training and mask-fusion methods are assumed to be already written. The reporting pipeline described here starts from the fused tumor mask and the four co-registered MRI sequences.

The current intended tumor-mask source for reporting is the class-specific ensemble:

`nnUNet_results/Dataset202_BraTS/class_ensembles/<subject>.nii.gz`

Labels are 0 = background, 1 = enhancing tumor (ET), 2 = non-enhancing tumor (NET), 3 = cystic/necrotic component (CC), and 4 = perilesional edema (ED). Tumor core (TC) is the union of labels 1–3. Whole tumor (WT) is the union of labels 1–4.

---

## Methods

### Overview of the reporting pipeline

After tumor segmentation, each case was converted into a structured, image-grounded reporting package and submitted to a two-stage large language model (LLM) workflow. The workflow was designed to produce a RAPNO-oriented research draft for later radiologist review. It was not designed to issue a clinical diagnosis, WHO grade, molecular subtype, or treatment recommendation.

The reporting pipeline had six computational stages:

1. Brain parcellation of the native T1-weighted image with SynthSeg.
2. Alignment check of the T1 image, tumor mask, and SynthSeg map.
3. Voxel-wise tumor–anatomy overlap on the native T1 grid.
4. Combined tumor–anatomy visualization.
5. Preparation of original MRI panels, segmentation overlays, and a structured case summary.
6. Two-stage Gemini report generation, local report checking, and optional correction.

No age, sex, symptoms, clinical history, pathology, or molecular results were supplied. The LLM was instructed not to invent these items.

### Anatomical parcellation and alignment

Native T1-weighted images (`*_0000.nii.gz`) were segmented with SynthSeg 2.0 using the robust model, cortical parcellation, and regional quality-control scores. SynthSeg produced an anatomical label map, regional volumes, and QC scores. These outputs were used only as anatomical context.

Before overlap analysis, the T1 image, tumor mask, and SynthSeg map were checked for shape, spacing, orientation, and affine concordance. If needed, label maps were resampled to the native T1 grid with nearest-neighbour interpolation. Alignment success required the tumor mask and SynthSeg map to share the T1 grid after this step.

### Tumor–anatomy overlap

Tumor–anatomy overlap was computed on the native T1 grid. For each tumor component and for WT, the pipeline recorded:

- overlap volume in mL;
- `percent_tumor_in_anatomy`, the fraction of that tumor component overlapping an anatomical region;
- `percent_anatomy_occupied`, the fraction of the anatomical region overlapped by the tumor component.

These quantities were treated as spatial correspondence after alignment. They were not treated as proof of invasion, infiltration, tissue destruction, or tumor origin.

A location–laterality block was then derived from the WT mask. Laterality used the tumor centroid relative to the volume midline: a negative offset from the midline was patient left. Anterior–posterior and superior–inferior positions were derived from the native orientation. The block also stored the top WT SynthSeg regions and hemisphere overlap volumes. This block was supplied to the LLM as the authoritative spatial reference, to be confirmed on the burned-in MRI orientation markers.

### Image and overlay preparation

Reporting used the four co-registered sequences:

- T1n: native T1-weighted
- T1c: post-contrast T1-weighted
- T2f: T2-FLAIR
- T2w: T2-weighted

All displayed panels used radiological convention. On axial and coronal views, marker R is patient right and appears on the viewer’s left. Marker A is anterior. Orientation letters were burned into every panel.

For each sequence, the following original, unsegmented MRI figures were generated:

- axial collage: 24 slices in a 4 × 6 layout;
- coronal collage: 20 slices in a 4 × 5 layout;
- sagittal collage: 20 slices in a 4 × 5 layout;
- multiplanar 3 × 3 figure: three slices in each of the axial, coronal, and sagittal planes.

A matched axial comparison figure placed the same axial slices from all four sequences in one panel, so that T1n and T1c could be compared directly for enhancement and hemorrhage.

Segmentation overlays were generated only for components present in the mask:

- ET, NET, and WT: axial overlays on T1n, T1c, T2f, and T2w, plus a T1c multiplanar overlay;
- CC and ED, when nonzero: T1c axial and T1c multiplanar overlays.

TC overlays were not generated, because TC is the union of ET, NET, and CC. Overlay colors were ET red, NET lime, CC dodger blue, ED yellow, and WT cyan. Overlay headers could display voxel counts, but the LLM was instructed to ignore those numbers and to copy volumes only from the structured case summary.

A combined tumor–anatomy figure showed the tumor mask on T1 with the principal SynthSeg regions. This figure was included as anatomical context, not as independent diagnostic evidence.

The full staged Gemini image set therefore contained:

- 17 original MRI figures: 4 sequences × 4 views, plus the matched axial comparison;
- up to 19 segmentation overlays;
- 1 combined tumor–anatomy figure.

The maximum full set was 37 images. The actual count was lower when CC or ED was absent.

### Structured case summary given to the LLM

For each subject, a JSON case summary was assembled and treated as the only authoritative numerical source. It contained:

- subject ID;
- empty demographic fields, with a note that verified demographics were not supplied;
- label definitions for ET, NET, CC, ED, TC, and WT;
- component volumes in mL, voxel counts, and mm³;
- consistency checks that TC equals ET + NET + CC and that WT equals TC + ED;
- top anatomical overlaps, with both percentage definitions;
- SynthSeg label counts and regional QC scores;
- tumor laterality and the location–laterality block;
- display-orientation rules;
- an excerpt of the SynthSeg validation report;
- reporting guardrails.

The guardrails required the model to use only supplied data; not to infer histology or molecular subtype; not to treat enhancement alone as high grade; to compare T1n with T1c before describing enhancement or hemorrhage; to confirm laterality on MRI markers; to copy volumes only from the case summary; not to call atlas overlap invasion; to distinguish component volumes from composite TC/WT totals; not to treat SynthSeg QC as diagnostic confidence; and to label the output as a research draft.

### What was given to the LLM

The reporting model was Gemini, configured locally as `gemini-3.5-flash`. Each case was processed independently. The radiologist reference report was **not** given to the LLM during generation.

#### Stage 1: image interpretation

Stage 1 received:

- the Stage 1 prompt (`02_image_interpretation.md`);
- learned correction rules (`04_learned_rules.md`);
- the subject ID;
- the location–laterality block;
- an optional findings vocabulary;
- the selected MRI figures, each with filename, category, component, sequence, and view metadata.

The Stage 1 prompt asked the model to review only the images actually supplied and to produce a structured Markdown interpretation with these sections:

1. Image inventory and evidence reviewed
2. Original MRI observations by sequence
3. Lesion location, morphology, and apparent extent
4. Signal and enhancement characteristics
5. Cystic, necrotic, or solid components
6. Edema and mass effect
7. Midline-shift effect
8. Segmentation-overlay observations, marked as model-derived
9. Anatomical-visualization observations
10. Cross-sequence synthesis and provisional imaging pattern
11. Image quality, uncertainty, and limitations
12. Items requiring radiologist verification
13. Reference-report comparison, only if a radiologist report had been supplied

The model was told to look for the following, and to state “not assessable” rather than invent a negative finding:

- lesion site, laterality, and deep nuclear location when the mass was thalamic, capsular, or otherwise deep;
- sequence-specific signal relative to nearby brain;
- enhancement pattern only after comparing T1n with T1c, without defaulting every enhancing mass to rim enhancement;
- cystic, necrotic, or solid appearance only when visible;
- surrounding T2/FLAIR abnormality;
- mass effect, ventricular compression, midline shift, and hydrocephalus, only if visible;
- hemorrhage only after comparing T1n with T1c;
- overlay alignment and possible mask–image mismatch;
- tiny isolated labels, which were not to be called tumor or edema unless corroborated on the original MRI.

Evidence priority in Stage 1 was:

1. original MRI without overlays;
2. original MRI with overlays, checked against the underlying image;
3. tumor masks as model predictions only;
4. anatomical visualizations as approximate atlas context;
5. QC figures as technical context only.

#### Stage 2: report synthesis

Stage 2 received:

- the Stage 2 prompt (`01_brain_tumor_mri_report.md`);
- the same learned rules;
- the optional section vocabulary for Findings, Impression, Type, Characterization, Grade, Summary, and Any other;
- the subject ID;
- the location–laterality block;
- the structured case-summary JSON;
- the Stage 1 interpretation, labeled as model-generated text rather than ground truth.

Stage 2 was asked to write a complete research-draft report. Evidence priority was:

1. original MRI and image-specific observations;
2. Stage 1 interpretation, checked against the images when available;
3. quantitative files for exact measurements;
4. segmentation overlays for model-predicted spatial extent;
5. anatomical overlap for approximate spatial correspondence;
6. a reference radiologist report only if explicitly supplied. In the generation runs reported here, the reference report was not supplied.

The vocabulary was optional wording only. A listed term could be used only when it accurately described the case. The vocabulary was not evidence and was not a diagnosis source.

### Image-set modes

Three image-set modes were implemented.

**Full mode** uploaded the complete staged set, typically 35–37 images, including coronal and sagittal collages, multiplanar figures, all selected overlays, and the anatomy figure.

**Fast mode** uploaded about 9–10 high-yield images:

Required original images:

- matched axial comparison of T1n, T1c, T2f, and T2w;
- T1n axial collage;
- T1c axial collage;
- T2f axial collage;
- T1c multiplanar 3 × 3 figure;
- combined tumor–anatomy figure.

Preferred overlays, added until the 10-image limit:

- WT on T1c, axial;
- ET on T1c, axial;
- NET on T2f, axial;
- ED on T1c, axial, if ED was present;
- CC on T1c, axial, if CC was present.

If a preferred overlay was absent, fallback images were used, including the WT T1c multiplanar overlay, NET on T1c, the T2w axial collage, and WT on T2f.

**Auto mode**, the default, started with the fast set. If the local checker found warnings, the report was corrected once. If warnings remained, the case was regenerated with the full image set.

### Required report format

The synthesized report was required to use this structure:

```text
# Brain MRI Report — Research Draft
Subject/Case ID
Status: Automated research draft; requires qualified radiologist review.

1. Examination and available data
2. Findings
3. Impression
4. Type
5. Characterization
6. Grade
7. Summary
8. Any other
9. Tumor segmentation and quantitative measurements
10. Anatomical distribution / spatial overlap
11. Image, segmentation, and anatomical QC
12. Limitations and data discrepancies
13. Review checklist
```

Every heading had to be present, even if the content was “Not available from the supplied data.” Examination listed only the MRI sequences actually supplied. Findings had to be written primarily from the original MRI and had to cover location and laterality, morphology, sequence-specific signal, enhancement after T1n–T1c comparison, solid/cystic/necrotic appearance, hemorrhage, edema, and mass effect when assessable. Slice-index ranges were forbidden.

Type, if given, had to be labeled as a radiologic impression, not a histopathologic diagnosis. Grade had to remain “Radiological grade cannot be reliably estimated from the available imaging data” unless necrosis, marked edema, and aggressive or infiltrative margins were all visible. Enhancement alone was not sufficient for a high-grade statement. Pediatric tumors such as pilocytic astrocytoma can enhance intensely and still be low grade.

Quantitative tables had to copy ET, NET, CC, ED, TC, and WT values exactly from the case summary. TC and WT were not to be added to their component volumes. Anatomical overlap had to be described as overlap or spatial correspondence, not invasion.

After synthesis, a local selection file (`04_report_selection.md`) copied the publication-facing named report, `{subject}.md`. The selected sections were:

1. Examination and available data
2. Findings
3. Impression
4. Type
5. Characterization
6. Grade
7. Tumor segmentation and quantitative measurements
8. Anatomical distribution / spatial overlap
9. Summary
10. Any other
11. Review checklist

The complete synthesized report, including QC and Limitations, was retained in `{subject}_report.md`. The Stage 1 interpretation was retained in `{subject}_interpretation.md`.

### Local report checker

After each synthesized report, a local checker ran without calling the LLM. It compared the report with the case summary and recorded warnings for:

- missing expected laterality terms in Findings/Impression;
- anterior/posterior wording that contradicted the location block;
- missing case-summary volumes;
- enhancement discussed without citing T1c or post-contrast images;
- a high-grade statement without documented necrosis, edema, and margins;
- a missing segmentation-source field.

The checker wrote `{subject}_report_qc.json`.

### Evaluation design: what was given

Evaluation used two sources. Neither source was used as hidden generation input.

1. **Local checker output.** This used only the generated report and the structured case summary.
2. **Original radiologist reports.** When a matching `.docx` report was present under `image_2_report/REPORTS/`, it was read only after generation. The evaluation extracted laterality mentions and a predefined set of location keywords, then compared them with the generated Findings and Impression.

The reference-report comparison recorded:

- dominant laterality in the reference report and in the generated report;
- location keywords present in each text;
- shared location keywords;
- severe errors, defined as a left/right mismatch or no shared major site term;
- an overall severity of `acceptable` or `severe`.

This automated comparison is a screening check. It is not a substitute for blinded radiologist scoring of report completeness, factual accuracy, or clinical usefulness.

A separate vocabulary-comparison file recorded which optional section terms appeared in the generated report. Absence of a vocabulary term was not treated as a report error.

---

## Results

### Reporting outputs

The reporting pipeline produced, for each processed subject:

- SynthSeg anatomical maps, volumes, and QC scores;
- alignment-validation reports;
- tumor–anatomy overlap tables and JSON summaries;
- a combined tumor–anatomy figure;
- original MRI panels and segmentation overlays;
- a structured case summary and image inventory;
- Stage 1 interpretation, full synthesized report, named selected report, checker JSON, and vocabulary comparison.

At the time of writing, named research-draft reports had been generated for nine validation subjects:

`BraTSPED_00002`, `00003`, `00005`, `00010`, `00017`, `00028`, `00029`, `00032`, and `00039`.

`BraTSPED_00046` had complete ensemble-based reporting inputs and a passed dry run, but report generation stopped after a Gemini free-tier daily quota error. The remaining validation cases had not yet completed named-report generation.

The nine completed reports did not all use the same tumor-mask source. This is important for interpretation of the current reporting results:

| Subject | Mask source used for the generated report | Image set used | Checker warnings | Reference-report screen |
|---|---|---|---|---|
| BraTSPED_00002 | not recorded in the case summary | not recorded | 1 | acceptable |
| BraTSPED_00003 | not recorded in the case summary | not recorded | 2 | acceptable |
| BraTSPED_00005 | earlier prediction folder | full, 34 images | 1 | acceptable |
| BraTSPED_00010 | earlier prediction folder | full, 34 images | 0 | acceptable |
| BraTSPED_00017 | reference `labelsTr` mask | auto, finished on fast, 10 images | 0 | acceptable |
| BraTSPED_00028 | reference `labelsTr` mask | fast, 10 images | 0 | acceptable |
| BraTSPED_00029 | class ensemble | auto, finished on fast, 10 images | 0 | acceptable |
| BraTSPED_00032 | class ensemble | auto, finished on fast, 10 images | 0 | acceptable |
| BraTSPED_00039 | class ensemble | auto, fell back to full, 35 images | 1 | acceptable |

Only `BraTSPED_00029`, `00032`, and `00039` currently have named reports generated from the final class-ensemble masks. Earlier reports remain useful as pipeline demonstrations, but they should not be pooled with the ensemble-based reports as if the mask source were identical.

### Ensemble-based reporting cases

The three reports generated from the class-ensemble masks illustrate the intended reporting pathway.

**BraTSPED_00029.** WT volume was 11.904 mL. ET was 4.288 mL, NET 6.381 mL, CC 1.235 mL, and ED 0.000 mL. The location block assigned a left-sided, anterior lesion. The named report described a solid-cystic mass centered in the left thalamus, with thick peripheral and nodular enhancement around a non-enhancing core. Auto mode used the fast 10-image set. After one correction, the checker passed. The reference-report screen was acceptable, with shared location terms including thalamus/thalamic and ventricle, and compatible left laterality.

**BraTSPED_00032.** WT volume was 64.837 mL. ET was 7.391 mL, NET 50.126 mL, CC 0.059 mL, and ED 7.261 mL. The location block assigned a right-sided lesion. The named report described a thick-walled rim-enhancing mass in the right parieto-occipital white matter, with surrounding edema and local ventricular compression. Auto mode used the fast 10-image set, and the checker passed on the first synthesized report. The reference-report screen was acceptable, with shared terms occipital and ventricle, and compatible right laterality.

**BraTSPED_00039.** WT volume was 56.699 mL. ET was 0.617 mL, NET 53.200 mL, CC 2.882 mL, and ED 0.000 mL. The location block assigned a midline lesion. The named report described an expansile posterior-fossa mass centered in the brainstem, with left-predominant cerebellar extension, fourth-ventricle effacement, and obstructive hydrocephalus. Auto mode started on the fast set, corrected the report, and then fell back to the full 35-image set because a checker warning remained. The final checker still recorded one anterior/posterior warning: the location block was anterior, while the report described a posterior-fossa mass. The reference-report screen remained acceptable, with shared terms brainstem, cerebellum, and pons.

These three cases show that the reporting package can carry sequence images, overlays, volumes, and anatomical context into a structured draft, while still leaving residual spatial-wording issues for human review.

### Checker results across completed reports

Among the nine named reports, five had no checker warnings (`00010`, `00017`, `00028`, `00029`, `00032`). Four had one or two warnings:

- `00002`: missing segmentation-source field;
- `00003`: high-grade wording without the required grade features, and missing segmentation-source field;
- `00005`: high-grade wording without the required grade features;
- `00039`: anterior/posterior wording relative to the location block.

The grade warnings are consistent with the reporting rule that enhancement, mass effect, or hydrocephalus alone are not enough for a high-grade statement. The `00039` warning shows that posterior-fossa anatomy can conflict with a centroid-based anterior/posterior label and should be reviewed on the images.

### Reference-report evaluation

For all nine completed reports, a matching radiologist `.docx` report was available and was used only as an evaluation key. In every case, the automated screen classified the generated report as `acceptable`: there was no left/right reversal and at least one major site term was shared with the reference report.

Laterality agreement was compatible for `00002`, `00003`, `00005`, `00017`, `00028`, `00029`, `00032`, and `00039`. For `00010`, the generated report was left-dominant, while the reference report used midline wording and did not mention left. The automated screen still classified the case as acceptable because it did not meet the severe-error definition.

Shared location terms were case-dependent. Examples include:

- `00005`: chiasm, hypothalamus, suprasellar region, thalamus, ventricle;
- `00017`: temporal lobe, ventricle;
- `00028`: occipital lobe, ventricle;
- `00029`: thalamus, ventricle;
- `00032`: occipital lobe, ventricle;
- `00039`: brainstem, cerebellum, pons.

This evaluation does **not** establish that the generated reports are clinically equivalent to the radiologist reports. Keyword overlap can miss errors in enhancement pattern, edema extent, ventricular compression, or differential diagnosis. A formal reader study is still required before any clinical claim.

### What the generated reports contain

The named reports follow the selected RAPNO-oriented research-draft format. Each report includes the supplied sequences, image-based findings, a numbered impression, a provisional radiologic type, characterization, a constrained grade statement, exact model-derived volumes, anatomical overlap, a short summary, additional caveats, and a review checklist. The reports repeatedly state that they are automated drafts requiring qualified radiologist review, and that type or grade statements are imaging impressions rather than histopathologic diagnoses.

The reports also preserve the numerical values from the case summary. For example, the ensemble-based `00032` report lists ET 7.391 mL, NET 50.126 mL, CC 0.059 mL, ED 7.261 mL, TC 57.576 mL, and WT 64.837 mL, matching the structured summary and the ensemble mask.

### Current limitations of the reporting results

The reporting results should be interpreted with the following limits:

- Only nine named reports have been generated, and only three of those currently use the final class-ensemble masks.
- Demographics, clinical history, DWI/ADC, and SWI/T2* were not supplied, so cellularity, microhemorrhage, and clinical context could not be assessed.
- Fast-mode reports see about 10 images. Coronal and sagittal findings are limited mainly to the T1c multiplanar figure and the anatomy figure unless full mode is used.
- Anatomical overlap can be affected by mass effect, registration error, and SynthSeg error. Some atlas labels near the midline or skull base may not match the MRI site and require review.
- The automated reference-report screen checks laterality and location keywords only.
- LLM outputs remain stochastic research drafts. They are not a clinical reporting system.

### What the reporting results test

The reporting result tests whether a case that has already been converted into images, overlays, and a structured JSON summary can be written as a sectioned research draft that a radiologist can review. The comparison is between the generated named report and the original radiologist report for the same subject. The radiologist report was withheld during generation and was read only afterward. Agreement is therefore a post hoc feasibility comparison, not a blinded reader study and not proof that the draft is clinically equivalent to expert reporting.

### Quantitative comparison with radiologist reports

Nine generated named reports were compared with the nine matching radiologist reports. Every generated report contained all 11 selected sections. Every radiologist report contained the seven narrative sections Findings, Impression, Type, Characterization, Grade, Summary, and Any other. The radiologist reports did not contain an examination inventory, an ET/NET/CC/ED volume table, an anatomical-overlap section, or a review checklist. Those four generated sections are additional structured outputs and cannot be scored as recall against the radiologist text.

The generated reports were substantially longer. Mean word counts were 1,084 words for a named generated report and 172 words for the matching radiologist report. Section-level means are shown below.

| Section | Mean generated words | Mean radiologist words | Generated reports containing the section | Radiologist reports containing the section |
|---|---:|---:|---:|---:|
| Findings | 275 | 59 | 9/9 | 9/9 |
| Impression | 85 | 14 | 9/9 | 9/9 |
| Type | 14 | 5 | 9/9 | 9/9 |
| Characterization | 76 | 19 | 9/9 | 9/9 |
| Grade | 51 | 9 | 9/9 | 9/9 |
| Summary | 41 | 23 | 9/9 | 9/9 |
| Any other | 65 | 25 | 9/9 | 9/9 |
| Quantitative measurements | present | absent | 9/9 | 0/9 |
| Anatomical overlap | present | absent | 9/9 | 0/9 |
| Review checklist | present | absent | 9/9 | 0/9 |

Findings location-keyword recall averaged 0.92 and precision averaged 0.56. Recall was 1.00 in seven cases, 0.75 in BraTSPED_00039, and 0.50 in BraTSPED_00010. The lower precision means the longer generated Findings named additional sites, such as ventricle, adjacent lobe, or brainstem, beyond the shorter radiologist Findings. Dominant laterality agreed in 8 of 9 cases. The exception was BraTSPED_00010, where the generated report was left-dominant and the radiologist report used midline wording. No case had a left/right reversal. All six component volumes in the generated quantitative table matched the JSON case summary in all 9 reports (54/54 values). The local checker had no warnings in 5 of 9 reports.

Grade statements were not directly comparable. All 9 radiologist reports assigned a radiologic grade or grade range. The generated reports were instructed not to assign a WHO grade and to leave grade unestimated unless necrosis, marked edema, and aggressive margins were all visible. Under that rule, 4 generated reports gave a directional lower- or higher-grade imaging impression that matched the radiologist direction (00002, 00003, 00028, 00032), 4 left grade unestimated when the radiologist assigned high grade (00010, 00017, 00029, 00039), and 1 suggested higher-grade features when the radiologist favored a lower-grade range (00005).

### Findings comparison for the three ensemble-based reports

The three reports generated from the final class-ensemble masks were read section by section against the radiologist Findings. Shared items and disagreements are listed below. This is a manual content check of the generated text, not a radiologist score.

| Case | Laterality and site | Enhancement | Cyst or necrosis | Edema | Mass effect | Hydrocephalus | Hemorrhage | Grade direction |
|---|---|---|---|---|---|---|---|---|
| 00029 | Both: left thalamus | Both present; generated described thick peripheral and nodular enhancement, radiologist described heterogeneous internal enhancement | Both present | Generated: minimal or absent, 0.000 mL. Radiologist: mild | Both: local ventricular or thalamic effect | Both: no significant hydrocephalus | Generated: no convincing T1 blood products. Radiologist: focal areas suggestive of hemorrhage | Generated: unestimated. Radiologist: WHO III–IV |
| 00032 | Both: right parieto-occipital | Both: peripheral and nodular enhancement | Both: central necrotic or cystic component | Both present; generated described extensive FLAIR abnormality, radiologist described mild edema | Both: compression of the right occipital horn | Generated: no obstructive hydrocephalus. Radiologist: not stated | Both: no convincing intralesional hemorrhage | Both: higher-grade imaging impression; radiologist stated WHO IV |
| 00039 | Shared: pons, brainstem, left cerebellum. Generated omitted vermis and left pulvinar | Generated: predominantly non-enhancing with a tiny mural focus. Radiologist: heterogeneous enhancement | Both: internal non-enhancing or cavitary component | Generated discussed edema as 0.0 mL. Radiologist did not state edema | Generated: fourth-ventricle effacement. Radiologist: expansion and cisternal distortion | Generated: obstructive hydrocephalus. Radiologist: no significant supratentorial hydrocephalus | Both: no definite hemorrhage | Generated: unestimated. Radiologist: WHO 4 |

### Example case: BraTSPED_00032 Findings

BraTSPED_00032 is the cleanest current ensemble example: the checker passed, laterality agreed, and the principal Findings elements agreed. The generated Findings contained 323 words and the radiologist Findings contained 55 words. The table below keeps one section only.

| Findings element | Radiologist report | Generated report |
|---|---|---|
| Site and laterality | Heterogeneous expansile intra-axial lesion in the right parieto-occipital region | Solitary thick-walled mass centered in the deep white matter of the right parieto-occipital region; centroid offset +26.31 mm to the right of midline |
| Composition | Mixed solid and cystic components, with central necrotic cystic areas | Thick irregular nodular peripheral wall surrounding a central fluid-intensity necrotic or cystic core |
| Enhancement | Peripheral and nodular internal enhancement | Thick circumferential rim-like enhancement with lobulated nodular borders; central cavity non-enhancing after T1n–T1c comparison |
| Signal | Not separately itemized | T1n-hypointense core; T2-hyperintense cavity; incomplete FLAIR suppression |
| Edema | Mild surrounding vasogenic edema | Extensive perilesional FLAIR hyperintensity in the right parietal and occipital white matter |
| Mass effect | Compression and near-complete obliteration of the right occipital horn | Compression and mild effacement of the occipital horn and posterior body of the right lateral ventricle |
| Hydrocephalus and midline shift | Not stated | No trapped horn or overt obstructive hydrocephalus; septum pellucidum centered without significant shift |
| Hemorrhage | No convincing intralesional hemorrhage | No macrohemorrhage on T1n; microhemorrhage not assessable because SWI/T2* was not supplied |
| Quantitative volumes | Not reported | ET 7.391 mL, NET 50.126 mL, CC 0.059 mL, ED 7.261 mL, TC 57.576 mL, WT 64.837 mL |

The generated Impression for this case favored a pediatric high-grade neuroepithelial neoplasm. The radiologist Impression was “pediatric high-grade glioma,” and the radiologist Grade was WHO Grade IV as a radiologic impression. The generated Grade stated a higher-grade imaging estimate and explicitly withheld a WHO grade.

### Suggested manuscript wording for the reporting result

A concise Results paragraph consistent with the current evidence is:

> Nine automated research drafts were compared with the matching radiologist reports after generation, without using those reports as model input. Every draft contained the 11 required sections. Mean length was 1,084 words, compared with 172 words in the radiologist reports. Findings location-keyword recall averaged 0.92 and dominant laterality agreed in 8 of 9 cases, with no left/right reversal. All 54 reported tumor-component volumes matched the structured case summary. In the three class-ensemble drafts, the principal site was reproduced, while enhancement pattern, edema extent, hemorrhage, and hydrocephalus still differed in individual cases. Grade statements were intentionally more conservative than the radiologist reports and were not assigned a WHO grade. These results support feasibility of structured draft generation and do not establish clinical equivalence to expert reporting.

---

## Evaluation appendix: inputs and outputs

### Generation inputs actually supplied to Gemini

- Selected PNG figures for that subject
- Image metadata: filename, category, component, sequence, view
- Subject ID
- Location–laterality block
- Structured case-summary JSON
- Stage 1 interpretation, in Stage 2 only
- Stage prompts, learned rules, and optional vocabulary

### Generation inputs deliberately withheld

- Radiologist reference report
- Age, sex, symptoms, history
- Pathology and molecular results
- Other subjects’ images or reports

### Evaluation inputs

- Generated report text
- Structured case summary
- Radiologist `.docx` report, used only after generation
- Optional vocabulary list, used only to record term overlap

### Evaluation outputs

- `{subject}_report_qc.json`
- `{subject}_vocabulary_comparison.md`
- Named report `{subject}.md`
- Full report `{subject}_report.md`
- Stage 1 interpretation `{subject}_interpretation.md`

---

## Manuscript-ready Methods paragraphs

The paragraphs below are written for direct insertion into the paper. They keep the same content as the detailed sections above, but in continuous publication prose.

### JSON construction

For each subject, a structured JSON case file was assembled and used as the sole authoritative numerical input to the language model. The file recorded the subject identifier, empty demographic fields, and the tumor-label definitions for enhancing tumor (ET), non-enhancing tumor (NET), cystic or necrotic component (CC), perilesional edema (ED), tumor core (TC), and whole tumor (WT). Component volumes were stored in millilitres, together with voxel counts and cubic-millimetre volumes measured on the native 1 mm isotropic grid. Internal consistency checks confirmed that TC equalled the union of ET, NET, and CC, and that WT equalled the union of TC and ED. The JSON also stored the leading tumor–anatomy overlaps, SynthSeg regional quality-control scores, tumor laterality, and a location–laterality block derived from the whole-tumor centroid. Laterality was defined from the offset of the tumor centroid relative to the volume midline, with a negative offset indicating patient left. Anterior–posterior position was derived from the native image orientation. Display rules, an excerpt of the alignment-validation report, and explicit reporting guardrails were included so that the model would copy measurements exactly, distinguish component volumes from composite TC and WT totals, and avoid treating atlas overlap as histological invasion. Age, sex, symptoms, clinical history, pathology, and molecular results were not available and were therefore left unset. The language model was instructed not to invent these items and not to take numerical values from overlay image headers.

### Image and overlay package

Each case was converted into a fixed set of review figures from the four co-registered sequences: native T1-weighted (T1n), post-contrast T1-weighted (T1c), T2-FLAIR (T2f), and T2-weighted (T2w). For every sequence, axial, coronal, and sagittal collages and a multiplanar figure were generated from the original, unsegmented MRI. A matched axial comparison placed the same slices from all four sequences in one panel so that T1n and T1c could be compared directly for enhancement and hemorrhage. Segmentation overlays were added only for components present in the mask: ET, NET, and WT were shown on axial images of all four sequences and on a T1c multiplanar view, whereas CC and ED, when nonzero, were shown on T1c axial and T1c multiplanar views. A combined tumor–anatomy figure displayed the tumor mask with the principal SynthSeg regions. All panels used radiological orientation, with marker R on the viewer’s left. The complete staged set contained 17 original MRI figures, up to 19 overlays, and one anatomy figure, for a maximum of 37 images. A shorter fast set of about 10 images retained the matched axial comparison, selected axial and multiplanar MRI panels, the anatomy figure, and the highest-yield overlays.

### Two-stage language-model reporting

Report generation used a two-stage Gemini workflow. In the first stage, the model received the selected images, image metadata, the subject identifier, the location–laterality block, and a prompt requiring an image-grounded interpretation. The model was asked to review only the images actually supplied and to describe lesion site, laterality, sequence-specific signal, enhancement after T1n–T1c comparison, cystic or necrotic appearance, edema, mass effect, hemorrhage, overlay concordance, and image limitations. Original unsegmented MRI was defined as the primary evidence. Overlays were treated as model predictions, and anatomical figures were treated as approximate atlas context. In the second stage, the model received the first-stage interpretation, the structured JSON case file, the location–laterality block, and a prompt requiring a complete research-draft report. The radiologist reference report was withheld during generation. The default auto mode began with the fast image set, applied one local correction if checker warnings were present, and regenerated the case with the full image set if warnings remained.

### Language-model interpretation and report sections

Report generation used a two-stage interpretation scheme. In Stage 1, the language model reviewed only the images actually supplied for that case and produced an image-grounded interpretation. Original unsegmented MRI was the primary evidence for signal, morphology, enhancement, edema, and mass effect. Segmentation overlays were used as model-predicted spatial extent and were checked against the underlying image. Anatomical figures and SynthSeg labels were used as approximate atlas context. The location–laterality block was treated as the authoritative spatial reference and was confirmed on the burned-in R/L/A/P markers. The model was instructed to state that a feature was not assessable when the supplied images did not support a finding, and to compare T1n with T1c before describing enhancement or hemorrhage.

In Stage 2, the model synthesized a complete research-draft report from the Stage 1 interpretation, the structured JSON case file, and the same location–laterality block. Optional section vocabularies were supplied for Findings, Impression, Type, Characterization, Grade, Summary, and Any other. A listed term could be used only when it accurately described the case. The vocabulary was wording support and was not treated as evidence or as a diagnosis source. The radiologist reference report was withheld during generation.

The synthesized report contained 13 headings. The named report used for review retained 11 of those sections: Examination and available data, Findings, Impression, Type, Characterization, Grade, Tumor segmentation and quantitative measurements, Anatomical distribution / spatial overlap, Summary, Any other, and Review checklist. Image, segmentation, and anatomical QC, and Limitations and data discrepancies, remained in the complete synthesized report. Table 1 lists what the language model was given and what it was asked to interpret in each named-report section.

**Table 1. Language-model inputs and interpretation tasks for each named-report section.**

| Report section | What the LLM looks at | What the LLM was asked to interpret |
|---|---|---|
| 1. Examination and available data | Image inventory and sequence labels for the images actually supplied | Which of T1n, T1c, T2w, and T2f were available. Demographics, clinical history, and unsupplied sequences were not to be invented. |
| 2. Findings | Original MRI panels, matched axial T1n–T1c comparison, orientation markers, Stage 1 observations, and the location–laterality block | Lesion site and laterality, including a deep nuclear site when the mass was thalamic or capsular; morphology and margins; sequence-specific signal; enhancement pattern after T1n–T1c comparison; solid, cystic, or necrotic appearance; hemorrhage after T1n–T1c comparison; surrounding T2/FLAIR abnormality; mass effect, ventricular compression, midline shift, and hydrocephalus when visible. Slice-index ranges were not allowed. |
| 3. Impression | Findings, Stage 1 cross-sequence synthesis, and original MRI | A concise numbered synthesis of the principal image-supported findings, with a provisional radiologic impression or differential only when supported. Definitive pathology was not allowed. |
| 4. Type | Imaging pattern from Findings and Impression | A provisional radiologic lesion category, labeled as a radiologic impression rather than a histopathologic diagnosis. If unsupported, the section was to state that type was not established from the supplied data. |
| 5. Characterization | Supported descriptors already established in Findings | Location as cortical, subcortical, or deep; circumscription; solid, cystic, or necrotic appearance; signal; enhancement; and edema or mass effect, without repeating the full Findings section. |
| 6. Grade | Original MRI for necrosis or a non-enhancing cavity, marked edema, and aggressive or infiltrative margins | Radiological grade was to remain unestimated unless those three features were all visible. Contrast enhancement, heterogeneity, hydrocephalus, or mass effect alone were insufficient for a high-grade statement. Any provisional grade had to be labeled as an imaging-based estimate, not a WHO grade. |
| 7. Tumor segmentation and quantitative measurements | Structured JSON case file only | Exact ET, NET, CC, ED, TC, and WT volumes, voxel counts, and units. Overlay-header numbers were ignored. TC and WT were treated as composite totals and were not added to their component volumes. Absent components were noted only when the measured volume was zero. |
| 8. Anatomical distribution / spatial overlap | Tumor–anatomy overlap values, SynthSeg regions, and the combined tumor–anatomy figure | The leading spatial overlaps, with both `percent_tumor_in_anatomy` and `percent_anatomy_occupied`. Overlap was described as spatial correspondence after alignment, not as invasion, infiltration, or tumor origin. |
| 9. Summary | Findings, Impression, and the principal imaging pattern | One or two sentences integrating the most important findings and the provisional imaging pattern. |
| 10. Any other | Supplied caveats, Stage 1 verification items, and any explicitly provided reference report | Additional differentials marked as possibilities, requested clinicopathologic correlation, and caveats. Molecular alterations were not to be invented. Reference-report comparison was allowed only if a radiologist report had been supplied. |
| 11. Review checklist | Uncertain image findings, mask–image discordance, and source disagreement | Specific items for radiologist confirmation, especially laterality, enhancement, edema, mass effect, ventricular effects, and segmentation concordance. |

Stage 1 used a separate interpretation outline before these report sections were written. Table 2 lists the Stage 1 sections and the corresponding review task.

**Table 2. Stage 1 image-interpretation sections.**

| Stage 1 section | What the LLM looks at | What the LLM was asked to interpret |
|---|---|---|
| 1. Image inventory and evidence reviewed | Filenames, categories, sequences, and views of the images actually supplied | Which images were original MRI, overlays, anatomical figures, or duplicates, and which referenced images were absent. |
| 2. Original MRI observations by sequence | Unsegmented T1n, T1c, T2w, and T2f panels | Sequence-specific signal and visible lesion appearance, without forcing every checklist item. |
| 3. Lesion location, morphology, and apparent extent | Original MRI, orientation markers, and the location–laterality block | Anatomical site, laterality, deep versus lobar location, margins, and apparent extent. |
| 4. Signal and enhancement characteristics | T1n compared with T1c, plus T2w and T2f | Native signal and the actual enhancement pattern, without defaulting every enhancing mass to rim enhancement. |
| 5. Cystic, necrotic, or solid components | Original MRI appearance of the lesion core and rim | Whether cystic, necrotic, or solid components were visually supported. |
| 6. Edema and mass effect | T2/FLAIR abnormality, ventricles, and surrounding brain | Surrounding edema-like signal, ventricular compression, and hydrocephalus, only if visible. |
| 7. Midline-shift effect | Axial and coronal MRI with orientation markers | Whether septal or midline shift was present, absent, or not assessable. |
| 8. Segmentation-overlay observations | ET, NET, WT, and, when present, CC and ED overlays | Overlay alignment, mask coverage, and possible mismatch with the original MRI. Overlay labels were model predictions, not pathology. |
| 9. Anatomical-visualization observations | Combined tumor–anatomy figure and SynthSeg regions | Approximate anatomical correspondence, with allowance for mass effect, registration error, and atlas error. |
| 10. Cross-sequence synthesis and provisional imaging pattern | All reviewed original MRI sequences together | An integrated imaging pattern, labeled as provisional and not as a definitive diagnosis. |
| 11. Image quality, uncertainty, and limitations | Image quality, missing sequences, and fast-mode coverage | Motion, artifacts, incomplete views, and features that could not be assessed, including missing DWI or SWI. |
| 12. Items requiring radiologist verification | Discordant or uncertain observations | Findings that required human confirmation before any clinical use. |

After synthesis, the named report kept the 11 sections in Table 1. The complete synthesized report and the Stage 1 interpretation were retained for audit. Findings were written primarily from the original MRI. Volumes were copied exactly from the JSON case file. Anatomical overlap was described as spatial correspondence.

### Evaluation metrics

Generated reports were scored after generation. The radiologist report was withheld from the language model and used only as an evaluation key. Because the generated drafts and the radiologist reports differ in length and section structure, word counts and keyword screens were not used as the primary endpoints. The primary endpoints were structured clinical metrics that can be recomputed from the report text.

Section completeness was the fraction of the 11 named-report sections that were present. Lexical overlap was measured with ROUGE-1, ROUGE-2, and ROUGE-L F1 between generated and radiologist Findings, and with ROUGE-L F1 for Impression and for the seven shared narrative sections. ROUGE was treated as a secondary measure, because a longer structured draft can have low n-gram overlap with a short radiologist paragraph even when the clinical content agrees.

Laterality accuracy was the fraction of cases in which the dominant side in generated Findings and Impression matched the radiologist Findings and Impression. A left/right reversal was counted separately. Location was scored on a closed set of anatomical concepts with synonym expansion, including thalamus/thalamic/thalami, cerebellum/cerebellar, and ventricle/ventricular. Location precision, recall, and F1 were computed per case and then averaged.

Imaging features were enhancement, edema, cyst or necrosis, mass effect, hydrocephalus, hemorrhage, and midline shift. Each feature was labeled present, absent, uncertain, or not mentioned, using negation-aware sentence matching. Radiologist-feature recall was the fraction of features stated as present or absent by the radiologist that the generated report recovered with the same polarity. Feature agreement was the fraction of features mentioned by both reports that had the same polarity. Volume fidelity was the fraction of ET, NET, CC, ED, TC, and WT values copied exactly from the JSON case file. Constraint compliance required a research-draft label, a radiologic-impression label in Type, all named sections, exact volumes, and no generated WHO grade. These automated metrics are reproducible text comparisons. They are not a blinded radiologist reader study.

---

## Manuscript-ready Results paragraphs

### Reporting outputs

The reporting pipeline produced, for each processed subject, a SynthSeg anatomical map, an alignment check, tumor–anatomy overlap measurements, original MRI panels, segmentation overlays, a structured JSON case file, and a two-stage research-draft report. Named reports were available for nine validation subjects: BraTSPED_00002, 00003, 00005, 00010, 00017, 00028, 00029, 00032, and 00039. Of these, BraTSPED_00029, 00032, and 00039 were generated from the final class-ensemble masks. The earlier reports used previously available mask sources and are therefore reported separately from the ensemble-based cases. BraTSPED_00046 had complete ensemble-based inputs, but report generation stopped after a daily language-model quota limit.

### Ensemble-based draft reports

In the three ensemble-based cases, the named reports reproduced the JSON volumes exactly and described the principal MRI site. BraTSPED_00029 had a whole-tumor volume of 11.904 mL, with ET 4.288 mL, NET 6.381 mL, CC 1.235 mL, and no measured edema. The draft described a left thalamic solid-cystic mass with peripheral and nodular enhancement. BraTSPED_00032 had a whole-tumor volume of 64.837 mL, with ET 7.391 mL, NET 50.126 mL, CC 0.059 mL, and ED 7.261 mL. The draft described a right parieto-occipital rim-enhancing mass with surrounding edema. BraTSPED_00039 had a whole-tumor volume of 56.699 mL, with ET 0.617 mL, NET 53.200 mL, CC 2.882 mL, and no measured edema. The draft described a brainstem-centered posterior-fossa mass with cerebellar extension and obstructive hydrocephalus. Auto mode completed BraTSPED_00029 and BraTSPED_00032 on the fast image set. BraTSPED_00039 required fallback to the full image set after a residual checker warning.

### Automated evaluation metrics

Nine generated named reports were scored against the matching radiologist reports. All 9 drafts contained the 11 required sections, copied all 54 tumor-component volumes exactly, and met the reporting constraints, including withholding of a WHO grade. The local checker passed in 5 of 9 reports.

Lexical overlap was low, as expected for a long structured draft compared with a short radiologist paragraph. Mean Findings ROUGE-1 F1 was 0.255, ROUGE-2 F1 was 0.082, and ROUGE-L F1 was 0.149. Impression ROUGE-L F1 was 0.093, and ROUGE-L F1 across the seven shared narrative sections was 0.147.

The clinical metrics were higher than the lexical scores. Laterality accuracy was 0.889 (8/9), with no left/right reversal. The single laterality disagreement was BraTSPED_00010, where the generated report was left-dominant and the radiologist report used midline wording. Mean location recall was 0.952, precision was 0.538, and F1 was 0.674. The lower precision reflects additional adjacent sites named in the longer generated Findings.

Radiologist-feature recall was 0.750. When both reports stated a feature as present or absent, polarity agreed in 0.892 of those co-mentioned features. Enhancement and mass effect were recovered in all radiologist-stated cases. Edema recall was 5/6, cyst or necrosis recall was 5/7, hydrocephalus recall was 3/7, and hemorrhage recall was 3/7. The hemorrhage misses included cases in which the radiologist reported hemorrhage and the generated report, which had no SWI/T2* images, stated that macroscopic hemorrhage was not seen.

In the three class-ensemble reports, laterality accuracy was 1.000, location F1 was 0.724, radiologist-feature recall was 0.933, and feature agreement was 0.933. BraTSPED_00032 recovered every radiologist-stated Findings feature with the same polarity. BraTSPED_00039 remained the main ensemble disagreement: the generated report described obstructive hydrocephalus, whereas the radiologist report stated that significant supratentorial hydrocephalus was absent.

**Table 3. Report-evaluation metrics against radiologist reports.**

| Metric | All 9 reports | Class-ensemble reports, n = 3 |
|---|---:|---:|
| Section completeness | 1.000 | 1.000 |
| Findings ROUGE-1 F1 | 0.255 | 0.219 |
| Findings ROUGE-2 F1 | 0.082 | 0.073 |
| Findings ROUGE-L F1 | 0.149 | 0.136 |
| Impression ROUGE-L F1 | 0.093 | 0.117 |
| Shared-section ROUGE-L F1 | 0.147 | 0.155 |
| Laterality accuracy | 0.889 | 1.000 |
| Left/right reversals | 0 | 0 |
| Location precision | 0.538 | 0.635 |
| Location recall | 0.952 | 0.857 |
| Location F1 | 0.674 | 0.724 |
| Radiologist-feature recall | 0.750 | 0.933 |
| Feature agreement when both mentioned | 0.892 | 0.933 |
| Volume exact-match rate | 1.000 | 1.000 |
| Constraint compliance | 1.000 | 1.000 |
| Checker pass rate | 0.556 | 0.667 |

**Table 4. Feature-level recovery of radiologist-stated Findings.**

| Feature | Radiologist stated | Recovered with same polarity | Recall | Agreement when both mentioned |
|---|---:|---:|---:|---:|
| Enhancement | 9 | 9 | 1.000 | 1.000 |
| Edema | 6 | 5 | 0.833 | 0.833 |
| Cyst or necrosis | 7 | 5 | 0.714 | 1.000 |
| Mass effect | 7 | 7 | 1.000 | 1.000 |
| Hydrocephalus | 7 | 3 | 0.429 | 0.750 |
| Hemorrhage | 7 | 3 | 0.429 | 0.600 |
| Midline shift | 1 | 1 | 1.000 | 1.000 |

### Results summary paragraph

Nine automated research drafts were compared with the matching radiologist reports after generation, without using those reports as model input. Every draft contained the 11 required sections and copied all tumor-component volumes exactly. Lexical overlap was low (Findings ROUGE-L F1 0.149), which is expected because the drafts are longer and more structured than the radiologist paragraphs. Clinical agreement was higher: laterality accuracy was 0.889 with no left/right reversal, location F1 was 0.674, radiologist-feature recall was 0.750, and feature polarity agreed in 0.892 of co-mentioned features. Enhancement and mass effect were recovered in every radiologist-stated case, whereas hydrocephalus and hemorrhage were less consistently recovered. These metrics support feasibility of structured draft generation and do not establish clinical equivalence to expert reporting.

### Example report in tabular form: BraTSPED_00032

The paragraph above reports cohort-level metrics. Table 5 shows one class-ensemble report, BraTSPED_00032, section by section. This case was chosen because the checker passed, laterality agreed, all six volumes matched the case summary, and every radiologist-stated Findings feature was recovered with the same polarity. The table is an illustration of report content. It is not a substitute for the cohort metrics in Tables 3 and 4.

For this case, Findings ROUGE-L F1 was 0.143, location F1 was 0.800, laterality agreed, radiologist-feature recall was 1.000, and volume exact match was 6/6.

**Table 5. BraTSPED_00032 generated report compared with the radiologist report.**

| Report section | Radiologist report | Generated report | Agreement note |
|---|---|---|---|
| Examination and available data | Not listed as a separate section | T1n, T1c, T2w, and T2-FLAIR supplied | Generated report adds the sequence inventory |
| Findings: site and laterality | Right parieto-occipital intra-axial lesion | Right parieto-occipital deep white-matter mass; centroid +26.31 mm to the right of midline | Agree |
| Findings: composition | Mixed solid and cystic components; central necrotic cystic areas | Thick nodular peripheral wall around a central necrotic or cystic core | Agree |
| Findings: enhancement | Peripheral and nodular internal enhancement | Thick circumferential rim-like enhancement after T1n–T1c comparison; central cavity non-enhancing | Agree on enhancement; generated wording is more specific |
| Findings: edema | Mild surrounding vasogenic edema | Extensive perilesional FLAIR hyperintensity in the right parietal and occipital white matter | Both present; generated describes greater extent |
| Findings: mass effect | Compression and near-complete obliteration of the right occipital horn | Compression and mild effacement of the right occipital horn and posterior ventricular body | Both present; generated describes milder ventricular effect |
| Findings: hemorrhage | No convincing intralesional hemorrhage | No macrohemorrhage on T1n; microhemorrhage not assessable without SWI/T2* | Agree on macroscopic hemorrhage |
| Impression | Imaging features highly suggestive of a pediatric high-grade glioma | Right parieto-occipital rim-enhancing mass with necrosis, edema, and occipital-horn compression; differential includes pediatric high-grade glioma | Agree on principal diagnosis direction |
| Type | Intra-axial supratentorial infiltrative glial tumor | High-grade neuroepithelial/glial neoplasm spectrum, labeled as radiologic impression | Both provisional; generated type is more specific |
| Characterization | Large heterogeneous solid-cystic mass with necrosis, peripheral and nodular enhancement, infiltrative margins, and marked ventricular compression | Right parieto-occipital location; solid-cystic/necrotic architecture; thick peripheral enhancement; edema and occipital-horn effacement | Agree |
| Grade | WHO Grade IV, radiologic impression | Higher-grade imaging estimate; WHO grade withheld | Direction agrees; generated report does not assign a WHO grade |
| Quantitative measurements | Not reported | ET 7.391 mL, NET 50.126 mL, CC 0.059 mL, ED 7.261 mL, TC 57.576 mL, WT 64.837 mL | Generated report adds exact mask-derived volumes |
| Anatomical overlap | Not reported | Leading WT overlap with right cerebral white matter, 8.946 mL | Generated report adds atlas overlap; left entorhinal and lingual labels require review |
| Summary | Right parieto-occipital enhancing solid-cystic mass with necrosis and ventricular compression, consistent with pediatric high-grade glioma | Right parieto-occipital rim-enhancing necrotic mass with edema and occipital-horn compression; favors high-grade pediatric neuroepithelial neoplasm | Agree |
| Any other | Possible glioblastoma, diffuse hemispheric glioma, or high-grade astrocytoma; molecular correlation recommended | Differential includes high-grade glioma, embryonal tumor, or abscess; tissue and molecular correlation recommended | Both request tissue diagnosis; generated report does not assert molecular results |
| Review checklist | Not reported | Verify laterality, DWI/ADC, SWI/T2*, spine screening, and mask boundaries | Generated report adds review items |
