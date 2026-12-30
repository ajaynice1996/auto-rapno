# Automated pediatric brain-tumor MRI reporting

This file contains draft theory, Methods, and Results text for the reporting section of the manuscript. Segmentation-model training and mask-fusion methods are assumed to be already written. The reporting pipeline described here starts from the tumor mask and the four co-registered MRI sequences.

The intended tumor-mask source for reporting is the class-specific ensemble:

`nnUNet_results/Dataset202_BraTS/class_ensembles/<subject>.nii.gz`

Labels are 0 = background, 1 = enhancing tumor (ET), 2 = non-enhancing tumor (NET), 3 = cystic/necrotic component (CC), and 4 = perilesional edema (ED). Tumor core (TC) is the union of labels 1–3. Whole tumor (WT) is the union of labels 1–4.

The current reporting evaluation uses 15 completed named reports through BraTSPED_00065, together with the matching concise all-section reports. Mask sources in that 15-case set are mixed and are reported separately.

---

## Theoretical framework

Pediatric brain-tumor MRI reporting requires a reviewable draft that states lesion site and laterality, sequence-specific signal, enhancement after comparison of native and post-contrast T1, cystic or necrotic appearance, edema, mass effect, hydrocephalus, hemorrhage, and midline shift. The same draft must keep model-derived tumor compartments separate from imaging interpretation. ET, NET, CC, and ED are segmentation labels. They support quantitative reporting. They do not establish histology, WHO grade, or molecular subtype.

The reporting problem is therefore a grounded synthesis task. The language model receives four co-registered sequences (T1n, T1c, T2w, and T2-FLAIR), segmentation overlays, anatomical parcellation, and a structured case summary. Age, sex, symptoms, clinical history, pathology, molecular results, and the radiologist report are withheld. The intended product is a RAPNO-oriented research draft for later radiologist review.

Two design constraints follow from that theory. Imaging claims must be traceable to the supplied MRI, and numerical claims must be copied from the structured case summary. The draft must also remain conservative where the supplied data cannot support a clinical conclusion. Enhancement alone is insufficient for a high-grade statement, because pediatric tumors such as pilocytic astrocytoma can enhance intensely and remain low grade. Anatomical overlap is spatial correspondence after alignment. It is spatial correspondence, not proof of invasion.

A second theoretical question is report form. A long structured draft can preserve evidence, measurements, and review items. A radiologist Findings paragraph is shorter and closer to clinical reading style. The pipeline therefore keeps the full named report unchanged and writes a second all-section report whose Findings are condensed locally from that named report. The concise report tests whether the same clinical content can be carried at a length comparable to the radiologist Findings.

Evaluation follows the same theory. Because the generated drafts and the radiologist reports differ in length and section structure, n-gram overlap is a secondary measure. The primary endpoints are structured clinical comparisons that can be recomputed from Findings and Impression: laterality, anatomical location, feature polarity, exact volume copying, reporting constraints, and a local checker. These automated scores are a feasibility screen. They do not replace a blinded radiologist reader study.

---

## Methods

### Overview of the reporting pipeline

After tumor segmentation, each case was converted into a structured, image-grounded reporting package and submitted to a two-stage large language model (LLM) workflow. The workflow was designed to produce a RAPNO-oriented research draft for later radiologist review. It was not designed to issue a clinical diagnosis, WHO grade, molecular subtype, or treatment recommendation.

The reporting pipeline had seven computational stages:

1. Brain parcellation of the native T1-weighted image with SynthSeg.
2. Alignment check of the T1 image, tumor mask, and SynthSeg map.
3. Voxel-wise tumor–anatomy overlap on the native T1 grid.
4. Combined tumor–anatomy visualization.
5. Preparation of original MRI panels, segmentation overlays, and a structured case summary.
6. Two-stage Gemini report generation, local report checking, and optional correction.
7. Local condensation of the named report into a concise all-section report and PDF.

No age, sex, symptoms, clinical history, pathology, or molecular results were supplied. The LLM was instructed not to invent these items.

### Anatomical parcellation and alignment

Native T1-weighted images (`*_0000.nii.gz`) were segmented with SynthSeg 2.0 using the robust model, cortical parcellation, and regional quality-control scores. SynthSeg produced an anatomical label map, regional volumes, and QC scores. These outputs were used only as anatomical context.

Before overlap analysis, the T1 image, tumor mask, and SynthSeg map were checked for shape, spacing, orientation, and affine concordance. If needed, label maps were resampled to the native T1 grid with nearest-neighbour interpolation. Alignment success required the tumor mask and SynthSeg map to share the T1 grid after this step.

### Tumor–anatomy overlap

Tumor–anatomy overlap was computed on the native T1 grid. For each tumor component and for WT, the pipeline recorded:

- overlap volume in mL;
- `percent_tumor_in_anatomy`, the fraction of that tumor component overlapping an anatomical region;
- `percent_anatomy_occupied`, the fraction of the anatomical region overlapped by the tumor component.

These quantities were treated as spatial correspondence after alignment. They were treated as spatial correspondence, not as proof of invasion, infiltration, tissue destruction, or tumor origin.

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

### Concise all-section report

After the named report existed, a local condenser wrote a second report, `{subject}_concise.md`, and a PDF. The named report was left unchanged. The concise report kept the same 11 sections. Findings were rewritten as a radiology-style paragraph condensed from the named report. Volumes and leading anatomical overlaps were taken from the prepared case summary when available. This step did not call Gemini and did not use the radiologist report.

The concise report is a second review product. It is closer in Findings length to a radiologist paragraph. It can omit statements that remain in the named report, so both products were scored.

### Local report checker

After each synthesized report, a local checker ran without calling the LLM. It compared the report with the case summary and recorded warnings for:

- missing expected laterality terms in Findings/Impression;
- anterior/posterior wording that contradicted the location block;
- missing case-summary volumes;
- enhancement discussed without citing T1c or post-contrast images;
- a high-grade statement without documented necrosis, edema, and margins;
- a missing segmentation-source field.

Checker warnings were recomputed for the 15-case evaluation after generated QC JSON files had been removed from the cleaned report folders.

### Evaluation design

Fifteen completed named reports through BraTSPED_00065 were scored:

`BraTSPED_00002`, `00003`, `00005`, `00010`, `00017`, `00028`, `00029`, `00032`, `00039`, `00046`, `00048`, `00052`, `00055`, `00064`, and `00065`.

BraTSPED_00082 was excluded because generation did not finish cleanly. The matching radiologist `.docx` report was read only after generation. The same evaluator scored the named report and the concise report.

Clinical comparison used Findings and Impression. Laterality was the dominant side by counts of left, right, and midline. A left/right reversal was counted separately. Location used a closed synonym set. Imaging features were enhancement, edema, cyst or necrosis, mass effect, hydrocephalus, hemorrhage, and midline shift. Each feature was labeled present, absent, uncertain, or not mentioned, using negation-aware sentence matching. Radiologist-feature recall counted only features stated as present or absent by the radiologist and required the same generated polarity. Volume fidelity required exact copying of ET, NET, CC, ED, TC, and WT. ROUGE measured wording overlap and was treated as secondary.

The 15 reports did not all use the same tumor-mask source:

| Mask source | Cases |
|---|---|
| Unrecorded earlier masks | 00002, 00003 |
| Earlier prediction folder | 00005, 00010 |
| Class ensemble | 00029, 00032, 00039 |
| `labelsTr` | 00017, 00028, 00046, 00048, 00052, 00055, 00064, 00065 |

These groups are reported separately. The 15 reports should not be pooled as one segmentation pathway.

This automated comparison is a screening check. It is not a substitute for blinded radiologist scoring of report completeness, factual accuracy, or clinical usefulness.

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
- Stage 1 interpretation, full synthesized report, named selected report, concise all-section report, and concise PDF.

Named and concise reports were available for the 15 validation subjects listed above. Only BraTSPED_00029, 00032, and 00039 currently have named reports generated from the final class-ensemble masks. The remaining reports used previously available or `labelsTr` mask sources and are therefore reported separately from the ensemble-based cases.

### Named-report evaluation

All 15 named reports contained the 11 selected sections and copied all 90 tumor-component volumes exactly. Mean length was 1,085 words, compared with 161 words in the radiologist reports. Mean Findings length was 289 words, compared with 54 words.

Lexical overlap was low, as expected for a long structured draft compared with a short radiologist paragraph. Mean Findings ROUGE-1 F1 was 0.230, ROUGE-2 F1 was 0.073, and ROUGE-L F1 was 0.136. Impression ROUGE-L F1 was 0.099. Shared-section ROUGE-L F1 was 0.144.

Clinical agreement was higher than the lexical scores. Location-keyword recall was 0.927, precision was 0.538, and F1 was 0.669. The lower precision reflects additional adjacent sites named in the longer generated Findings. Laterality matched in 10 of 15 cases by the word-count rule, and in 10 of 12 cases in which the radiologist stated a side. No case reversed left and right. Three radiologist brainstem reports (00055, 00064, 00065) never used left, right, or midline, while the generated drafts used midline. BraTSPED_00010 and BraTSPED_00052 remain laterality review items. For 00052, generated Findings place the mass 8.76 mm to the right, while the radiologist described left middle cerebellar peduncle and left cerebellar extension.

Radiologist-feature recall was 0.775. When both reports stated a feature as present or absent, polarity agreed in 0.859 of those co-mentioned features. Mass effect and midline shift were recovered in every radiologist-stated case. Enhancement recall was 0.933, cyst or necrosis 0.769, hemorrhage 0.692, edema 0.625, and hydrocephalus 0.444. Hydrocephalus was the least consistently recovered feature.

The local checker passed in 11 of 15 named reports. Warnings remained for a missing segmentation-source field in 00002 and 00003, higher-grade wording without the required grade features in 00003 and 00005, and anterior/posterior wording in 00039. Named drafts withheld a WHO grade in 14 of 15 cases. BraTSPED_00048 mentioned WHO grade only in a caveat that enhancement alone does not establish grade.

Grade statements were intentionally more conservative than the radiologist reports. All 15 radiologist reports assigned a grade or grade range. Directional agreement occurred in 4 of 15 named reports (00002, 00003, 00028, 00032). Ten generated reports left grade unestimated while the radiologist assigned high grade. BraTSPED_00005 used higher-grade wording while the radiologist favored WHO 1–2.

### Concise-report evaluation

All 15 concise reports also contained the 11 sections and copied all 90 volumes exactly. Mean length was 459 words. Mean concise Findings length was 58 words, close to the radiologist Findings mean of 54 words.

Because the concise Findings are closer in length and wording to the radiologist paragraphs, lexical and location scores rose. Findings ROUGE-1 F1 was 0.395, ROUGE-2 F1 was 0.145, and ROUGE-L F1 was 0.279. Location precision rose to 0.642, recall was 0.827, and F1 was 0.714. Laterality was unchanged at 10 of 15, with no left/right reversal.

Feature recall fell to 0.718, and co-mention agreement fell to 0.797. Mass-effect recall fell from 1.000 to 0.833, edema from 0.625 to 0.500, and hemorrhage from 0.692 to 0.615. Hydrocephalus recall remained 0.444. The drop occurred because shortening removed some named-report statements. BraTSPED_00002 lost the named mass-effect statement. BraTSPED_00029 lost edema, mass effect, and hemorrhage from the shortened Findings and Impression.

The checker passed in 9 of 15 concise reports. The automated constraint score for WHO-grade withholding was 0 because every concise Grade section contains the phrase “WHO grade withheld.” That phrase is a withholding statement. No concise report assigned a numeric WHO grade.

### Subgroup results

The first nine named reports retained laterality agreement in 8 of 9 cases, location F1 0.674, feature recall 0.750, and checker pass 5 of 9. The six later drafts among 00046–00065 had location F1 0.662, feature recall 0.815, and checker pass 6 of 6. Their laterality score was 2 of 6 by the word-count rule, largely because three radiologist reports left the side unstated.

The eight `labelsTr` named reports had laterality agreement in 4 of 8 cases, location F1 0.655, feature recall 0.784, and checker pass 8 of 8.

The three class-ensemble named reports had laterality accuracy 1.000, location F1 0.724, feature recall 0.933, and checker pass 2 of 3. BraTSPED_00032 remained the closest content match. BraTSPED_00039 remained a hydrocephalus disagreement: the generated report described obstructive hydrocephalus, whereas the radiologist report stated that significant supratentorial hydrocephalus was absent.

### Ensemble-based reporting cases

The three reports generated from the class-ensemble masks illustrate the intended reporting pathway.

**BraTSPED_00029.** WT volume was 11.904 mL. ET was 4.288 mL, NET 6.381 mL, CC 1.235 mL, and ED 0.000 mL. The named report described a solid-cystic mass centered in the left thalamus, with thick peripheral and nodular enhancement around a non-enhancing core. Laterality agreed. Feature recall was 1.000. On content read, generated hemorrhage and mild edema still differed from the radiologist report. The concise report dropped edema, mass effect, and hemorrhage.

**BraTSPED_00032.** WT volume was 64.837 mL. ET was 7.391 mL, NET 50.126 mL, CC 0.059 mL, and ED 7.261 mL. The named report described a thick-walled rim-enhancing mass in the right parieto-occipital white matter, with surrounding edema and local ventricular compression. Laterality agreed, location F1 was 0.800, and every radiologist-stated Findings feature was recovered with the same polarity.

**BraTSPED_00039.** WT volume was 56.699 mL. ET was 0.617 mL, NET 53.200 mL, CC 2.882 mL, and ED 0.000 mL. The named report described an expansile posterior-fossa mass centered in the brainstem, with left-predominant cerebellar extension, fourth-ventricle effacement, and obstructive hydrocephalus. The checker recorded one anterior/posterior warning: the location block was anterior, while the report described a posterior-fossa mass. The generated report omitted vermis and left pulvinar, and hydrocephalus differed from the radiologist report.

These three cases show that the reporting package can carry sequence images, overlays, volumes, and anatomical context into a structured draft, while still leaving residual spatial-wording and ventricular-effect issues for human review.

### Findings comparison for the three ensemble-based reports

The three reports generated from the final class-ensemble masks were read section by section against the radiologist Findings. Shared items and disagreements are listed below. This is a manual content check of the generated text, not a radiologist score.

| Case | Laterality and site | Enhancement | Cyst or necrosis | Edema | Mass effect | Hydrocephalus | Hemorrhage | Grade direction |
|---|---|---|---|---|---|---|---|---|
| 00029 | Both: left thalamus | Both present; generated described thick peripheral and nodular enhancement, radiologist described heterogeneous internal enhancement | Both present | Generated: minimal or absent, 0.000 mL. Radiologist: mild | Both: local ventricular or thalamic effect | Both: no significant hydrocephalus | Generated: no convincing T1 blood products. Radiologist: focal areas suggestive of hemorrhage | Generated: unestimated. Radiologist: WHO III–IV |
| 00032 | Both: right parieto-occipital | Both: peripheral and nodular enhancement | Both: central necrotic or cystic component | Both present; generated described extensive FLAIR abnormality, radiologist described mild edema | Both: compression of the right occipital horn | Generated: no obstructive hydrocephalus. Radiologist: not stated | Both: no convincing intralesional hemorrhage | Both: higher-grade imaging impression; radiologist stated WHO IV |
| 00039 | Shared: pons, brainstem, left cerebellum. Generated omitted vermis and left pulvinar | Generated: predominantly non-enhancing with a tiny mural focus. Radiologist: heterogeneous enhancement | Both: internal non-enhancing or cavitary component | Generated discussed edema as 0.0 mL. Radiologist did not state edema | Generated: fourth-ventricle effacement. Radiologist: expansion and cisternal distortion | Generated: obstructive hydrocephalus. Radiologist: no significant supratentorial hydrocephalus | Both: no definite hemorrhage | Generated: unestimated. Radiologist: WHO 4 |

### Example case: BraTSPED_00032

BraTSPED_00032 is the cleanest current ensemble example: laterality agreed, location F1 was 0.800, and every radiologist-stated Findings feature was recovered with the same polarity. The named Findings contained 314 words, the concise Findings contained 59 words, and the radiologist Findings contained 52 words.

| Findings element | Radiologist report | Named report | Concise report |
|---|---|---|---|
| Site and laterality | Heterogeneous expansile intra-axial lesion in the right parieto-occipital region | Solitary thick-walled mass centered in the deep white matter of the right parieto-occipital region; centroid offset +26.31 mm to the right of midline | Solitary thick-walled mass centered in the deep white matter of the right parieto-occipital region |
| Composition | Mixed solid and cystic components, with central necrotic cystic areas | Thick irregular nodular peripheral wall surrounding a central fluid-intensity necrotic or cystic core | Cystic or necrotic components present |
| Enhancement | Peripheral and nodular internal enhancement | Thick circumferential rim-like enhancement after T1n–T1c comparison; central cavity non-enhancing | Rim enhancement |
| Edema | Mild surrounding vasogenic edema | Extensive perilesional FLAIR hyperintensity in the right parietal and occipital white matter | Surrounding edema present |
| Mass effect | Compression and near-complete obliteration of the right occipital horn | Compression and mild effacement of the occipital horn and posterior body of the right lateral ventricle | Ventricular mass effect |
| Hydrocephalus and midline shift | Not stated | No overt obstructive hydrocephalus; septum pellucidum centered without significant shift | No hydrocephalus; no midline shift |
| Hemorrhage | No convincing intralesional hemorrhage | No macrohemorrhage on T1n; microhemorrhage not assessable because SWI/T2* was not supplied | No hemorrhage |
| Quantitative volumes | Not reported | ET 7.391 mL, NET 50.126 mL, CC 0.059 mL, ED 7.261 mL, TC 57.576 mL, WT 64.837 mL | Same six volumes |

The generated Impression favored a pediatric high-grade neuroepithelial neoplasm. The radiologist Impression was “pediatric high-grade glioma,” and the radiologist Grade was WHO Grade IV as a radiologic impression. The generated Grade stated a higher-grade imaging estimate and withheld a WHO grade.

### Priority review cases

- `00005`: grade direction disagrees with the radiologist.
- `00010`: missed hemorrhage, cyst, and hydrocephalus.
- `00052`: generated laterality against radiologist left cerebellar extension, and missed thalamic involvement.
- `00003`: internal laterality conflict between Stage 1 and atlas overlap.
- `00065`: generated hydrocephalus against radiologist no hydrocephalus.
- `00029` concise: edema, mass effect, and hemorrhage dropped from the shortened Findings.

### Current limitations of the reporting results

The reporting results should be interpreted with the following limits:

- Fifteen named reports have been generated, and only three of those currently use the final class-ensemble masks.
- Demographics, clinical history, DWI/ADC, and SWI/T2* were not supplied, so cellularity, microhemorrhage, and clinical context could not be assessed.
- Fast-mode reports see about 10 images. Coronal and sagittal findings are limited mainly to the T1c multiplanar figure and the anatomy figure unless full mode is used.
- Anatomical overlap can be affected by mass effect, registration error, and SynthSeg error. Some atlas labels near the midline or skull base may not match the MRI site and require review.
- Automated laterality uses word counts. Keyword features can miss paraphrases and negated statements.
- Named drafts are longer and more structured than the radiologist reports. Concise drafts are closer in length, but they can omit stated named-report findings.
- LLM outputs remain stochastic research drafts. They are not a clinical reporting system.

### What the reporting results test

The reporting result tests whether a case that has already been converted into images, overlays, and a structured JSON summary can be written as a sectioned research draft that a radiologist can review. The comparison is between the generated report and the original radiologist report for the same subject. The radiologist report was withheld during generation and was read only afterward. Agreement is therefore a post hoc feasibility comparison, not a blinded reader study and not proof that the draft is clinically equivalent to expert reporting.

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

- Named report `{subject}.md`
- Concise report `{subject}_concise.md`
- Structured case summary
- Radiologist `.docx` report, used only after generation

### Current kept report outputs

- Stage 1 interpretation `{subject}_interpretation.md`
- Full report `{subject}_report.md`
- Named report `{subject}.md`
- Concise report `{subject}_concise.md`
- Concise PDF `{subject}_concise.pdf`

### Evaluation files

- `evaluation_summary_15.json`
- `evaluation_summary_15_concise.json`
- `evaluation_content_15.json`
- `report_comparison_15.md`

---

## Manuscript-ready Methods paragraphs

The paragraphs below are written for direct insertion into the paper. They keep the same content as the detailed sections above, but in continuous publication prose.

### Reporting theory

Pediatric brain-tumor MRI reporting was treated as a grounded synthesis task. A reviewable draft had to state lesion site and laterality, sequence-specific signal, enhancement after T1n–T1c comparison, cystic or necrotic appearance, edema, mass effect, hydrocephalus, hemorrhage, and midline shift, while keeping model-derived ET, NET, CC, and ED volumes separate from imaging interpretation. The language model received the four co-registered sequences, segmentation overlays, anatomical parcellation, and a structured case summary. Age, sex, symptoms, clinical history, pathology, molecular results, and the radiologist report were withheld. The intended product was a RAPNO-oriented research draft for later radiologist review. Enhancement alone was insufficient for a high-grade statement. Anatomical overlap was described as spatial correspondence after alignment.

### JSON construction

For each subject, a structured JSON case file was assembled and used as the sole authoritative numerical input to the language model. The file recorded the subject identifier, empty demographic fields, and the tumor-label definitions for enhancing tumor (ET), non-enhancing tumor (NET), cystic or necrotic component (CC), perilesional edema (ED), tumor core (TC), and whole tumor (WT). Component volumes were stored in millilitres, together with voxel counts and cubic-millimetre volumes measured on the native 1 mm isotropic grid. Internal consistency checks confirmed that TC equalled the union of ET, NET, and CC, and that WT equalled the union of TC and ED. The JSON also stored the leading tumor–anatomy overlaps, SynthSeg regional quality-control scores, tumor laterality, and a location–laterality block derived from the whole-tumor centroid. Laterality was defined from the offset of the tumor centroid relative to the volume midline, with a negative offset indicating patient left. Anterior–posterior position was derived from the native image orientation. Display rules, an excerpt of the alignment-validation report, and explicit reporting guardrails were included so that the model would copy measurements exactly, distinguish component volumes from composite TC and WT totals, and avoid treating atlas overlap as histological invasion. Age, sex, symptoms, clinical history, pathology, and molecular results were not available and were therefore left unset. The language model was instructed not to invent these items and not to take numerical values from overlay image headers.

### Image and overlay package

Each case was converted into a fixed set of review figures from the four co-registered sequences: native T1-weighted (T1n), post-contrast T1-weighted (T1c), T2-FLAIR (T2f), and T2-weighted (T2w). For every sequence, axial, coronal, and sagittal collages and a multiplanar figure were generated from the original, unsegmented MRI. A matched axial comparison placed the same slices from all four sequences in one panel so that T1n and T1c could be compared directly for enhancement and hemorrhage. Segmentation overlays were added only for components present in the mask: ET, NET, and WT were shown on axial images of all four sequences and on a T1c multiplanar view, whereas CC and ED, when nonzero, were shown on T1c axial and T1c multiplanar views. A combined tumor–anatomy figure displayed the tumor mask with the principal SynthSeg regions. All panels used radiological orientation, with marker R on the viewer’s left. The complete staged set contained 17 original MRI figures, up to 19 overlays, and one anatomy figure, for a maximum of 37 images. A shorter fast set of about 10 images retained the matched axial comparison, selected axial and multiplanar MRI panels, the anatomy figure, and the highest-yield overlays.

### Two-stage language-model reporting

Report generation used a two-stage Gemini workflow. In the first stage, the model received the selected images, image metadata, the subject identifier, the location–laterality block, and a prompt requiring an image-grounded interpretation. The model was asked to review only the images actually supplied and to describe lesion site, laterality, sequence-specific signal, enhancement after T1n–T1c comparison, cystic or necrotic appearance, edema, mass effect, hemorrhage, overlay concordance, and image limitations. Original unsegmented MRI was defined as the primary evidence. Overlays were treated as model predictions, and anatomical figures were treated as approximate atlas context. In the second stage, the model received the first-stage interpretation, the structured JSON case file, the location–laterality block, and a prompt requiring a complete research-draft report. The radiologist reference report was withheld during generation. The default auto mode began with the fast image set, applied one local correction if checker warnings were present, and regenerated the case with the full image set if warnings remained.

### Language-model interpretation and report sections

Report generation used a two-stage interpretation scheme. In Stage 1, the language model reviewed only the images actually supplied for that case and produced an image-grounded interpretation. Original unsegmented MRI was the primary evidence for signal, morphology, enhancement, edema, and mass effect. Segmentation overlays were used as model-predicted spatial extent and were checked against the underlying image. Anatomical figures and SynthSeg labels were used as approximate atlas context. The location–laterality block was treated as the authoritative spatial reference and was confirmed on the burned-in R/L/A/P markers. The model was instructed to state that a feature was not assessable when the supplied images did not support a finding, and to compare T1n with T1c before describing enhancement or hemorrhage.

In Stage 2, the model synthesized a complete research-draft report from the Stage 1 interpretation, the structured JSON case file, and the same location–laterality block. Optional section vocabularies were supplied for Findings, Impression, Type, Characterization, Grade, Summary, and Any other. A listed term could be used only when it accurately described the case. The vocabulary was wording support and was not treated as evidence or as a diagnosis source. The radiologist reference report was withheld during generation.

The synthesized report contained 13 headings. The named report used for review retained 11 of those sections: Examination and available data, Findings, Impression, Type, Characterization, Grade, Tumor segmentation and quantitative measurements, Anatomical distribution / spatial overlap, Summary, Any other, and Review checklist. Image, segmentation, and anatomical QC, and Limitations and data discrepancies, remained in the complete synthesized report. After the named report was written, a local condenser produced a second all-section report with a concise Findings paragraph and a PDF. The condenser did not call the language model. Table 1 lists what the language model was given and what it was asked to interpret in each named-report section.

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

Generated reports were scored after generation. The radiologist report was withheld from the language model and used only as an evaluation key. Because the generated drafts and the radiologist reports differ in length and section structure, word counts and keyword screens were not used as the primary endpoints. The primary endpoints were structured clinical metrics that can be recomputed from the report text. Both the named report and the concise report were scored.

Section completeness was the fraction of the 11 named-report sections that were present. Lexical overlap was measured with ROUGE-1, ROUGE-2, and ROUGE-L F1 between generated and radiologist Findings, and with ROUGE-L F1 for Impression and for the seven shared narrative sections. ROUGE was treated as a secondary measure, because a longer structured draft can have low n-gram overlap with a short radiologist paragraph even when the clinical content agrees.

Laterality accuracy was the fraction of cases in which the dominant side in generated Findings and Impression matched the radiologist Findings and Impression. A left/right reversal was counted separately. Cases in which the radiologist report did not state left, right, or midline were also reported separately. Location was scored on a closed set of anatomical concepts with synonym expansion, including thalamus/thalamic/thalami, cerebellum/cerebellar, and ventricle/ventricular. Location precision, recall, and F1 were computed per case and then averaged.

Imaging features were enhancement, edema, cyst or necrosis, mass effect, hydrocephalus, hemorrhage, and midline shift. Each feature was labeled present, absent, uncertain, or not mentioned, using negation-aware sentence matching. Radiologist-feature recall was the fraction of features stated as present or absent by the radiologist that the generated report recovered with the same polarity. Feature agreement was the fraction of features mentioned by both reports that had the same polarity. Volume fidelity was the fraction of ET, NET, CC, ED, TC, and WT values copied exactly from the JSON case file. Constraint compliance required a research-draft label, a radiologic-impression label in Type, all named sections, exact volumes, and no generated WHO grade. These automated metrics are reproducible text comparisons. They are not a blinded radiologist reader study.

---

## Manuscript-ready Results paragraphs

### Reporting outputs

The reporting pipeline produced, for each processed subject, a SynthSeg anatomical map, an alignment check, tumor–anatomy overlap measurements, original MRI panels, segmentation overlays, a structured JSON case file, a two-stage research-draft report, and a concise all-section report. Named and concise reports were available for 15 validation subjects: BraTSPED_00002, 00003, 00005, 00010, 00017, 00028, 00029, 00032, 00039, 00046, 00048, 00052, 00055, 00064, and 00065. Of these, BraTSPED_00029, 00032, and 00039 were generated from the final class-ensemble masks. The other reports used previously available or `labelsTr` mask sources and are therefore reported separately from the ensemble-based cases. BraTSPED_00082 was excluded because generation did not finish cleanly.

### Ensemble-based draft reports

In the three ensemble-based cases, the named reports reproduced the JSON volumes exactly and described the principal MRI site. BraTSPED_00029 had a whole-tumor volume of 11.904 mL, with ET 4.288 mL, NET 6.381 mL, CC 1.235 mL, and no measured edema. The draft described a left thalamic solid-cystic mass with peripheral and nodular enhancement. BraTSPED_00032 had a whole-tumor volume of 64.837 mL, with ET 7.391 mL, NET 50.126 mL, CC 0.059 mL, and ED 7.261 mL. The draft described a right parieto-occipital rim-enhancing mass with surrounding edema. BraTSPED_00039 had a whole-tumor volume of 56.699 mL, with ET 0.617 mL, NET 53.200 mL, CC 2.882 mL, and no measured edema. The draft described a brainstem-centered posterior-fossa mass with cerebellar extension and obstructive hydrocephalus.

### Automated evaluation metrics

Fifteen generated named reports were scored against the matching radiologist reports. All 15 drafts contained the 11 required sections and copied all 90 tumor-component volumes exactly. Mean named-report length was 1,085 words, compared with 161 words in the radiologist reports. The local checker passed in 11 of 15 reports. Named drafts withheld a WHO grade in 14 of 15 cases.

Lexical overlap was low, as expected for a long structured draft compared with a short radiologist paragraph. Mean Findings ROUGE-1 F1 was 0.230, ROUGE-2 F1 was 0.073, and ROUGE-L F1 was 0.136. Impression ROUGE-L F1 was 0.099, and ROUGE-L F1 across the seven shared narrative sections was 0.144.

The clinical metrics were higher than the lexical scores. Laterality accuracy was 0.667 by the word-count rule (10/15), and 10/12 when the radiologist stated a side, with no left/right reversal. Mean location recall was 0.927, precision was 0.538, and F1 was 0.669. The lower precision reflects additional adjacent sites named in the longer generated Findings.

Radiologist-feature recall was 0.775. When both reports stated a feature as present or absent, polarity agreed in 0.859 of those co-mentioned features. Mass effect was recovered in every radiologist-stated case. Enhancement recall was 14/15, cyst or necrosis 10/13, hemorrhage 9/13, edema 5/8, and hydrocephalus 4/9.

The 15 concise reports kept all 11 sections and all 90 volumes. Mean concise Findings length was 58 words, close to the radiologist Findings mean of 54 words. Findings ROUGE-1 F1 rose to 0.395 and location F1 rose to 0.714. Feature recall fell to 0.718 because shortening removed some named-report statements. Hydrocephalus recall remained 0.444 in both products.

In the three class-ensemble reports, laterality accuracy was 1.000, location F1 was 0.724, radiologist-feature recall was 0.933, and feature agreement was 0.933. BraTSPED_00032 recovered every radiologist-stated Findings feature with the same polarity. BraTSPED_00039 remained the main ensemble disagreement: the generated report described obstructive hydrocephalus, whereas the radiologist report stated that significant supratentorial hydrocephalus was absent.

**Table 3. Report-evaluation metrics against radiologist reports.**

| Metric | Named reports, n = 15 | Concise reports, n = 15 | Class-ensemble named reports, n = 3 |
|---|---:|---:|---:|
| Section completeness | 1.000 | 1.000 | 1.000 |
| Mean report words | 1,085 | 459 | — |
| Mean Findings words | 289 | 58 | — |
| Findings ROUGE-1 F1 | 0.230 | 0.395 | 0.219 |
| Findings ROUGE-2 F1 | 0.073 | 0.145 | 0.073 |
| Findings ROUGE-L F1 | 0.136 | 0.279 | 0.136 |
| Impression ROUGE-L F1 | 0.099 | 0.112 | 0.117 |
| Shared-section ROUGE-L F1 | 0.144 | 0.219 | 0.155 |
| Laterality accuracy, word-count rule | 0.667 | 0.667 | 1.000 |
| Laterality accuracy when a side was stated | 10/12 | 10/12 | 3/3 |
| Left/right reversals | 0 | 0 | 0 |
| Location precision | 0.538 | 0.642 | 0.635 |
| Location recall | 0.927 | 0.827 | 0.857 |
| Location F1 | 0.669 | 0.714 | 0.724 |
| Radiologist-feature recall | 0.775 | 0.718 | 0.933 |
| Feature agreement when both mentioned | 0.859 | 0.797 | 0.933 |
| Volume exact-match rate | 1.000 | 1.000 | 1.000 |
| Checker pass rate | 0.733 | 0.600 | 0.667 |

**Table 4. Feature-level recovery of radiologist-stated Findings in 15 cases.**

| Feature | Radiologist stated | Named recovered | Named recall | Concise recovered | Concise recall |
|---|---:|---:|---:|---:|---:|
| Enhancement | 15 | 14 | 0.933 | 14 | 0.933 |
| Mass effect | 12 | 12 | 1.000 | 10 | 0.833 |
| Cyst or necrosis | 13 | 10 | 0.769 | 10 | 0.769 |
| Hemorrhage | 13 | 9 | 0.692 | 8 | 0.615 |
| Edema | 8 | 5 | 0.625 | 4 | 0.500 |
| Hydrocephalus | 9 | 4 | 0.444 | 4 | 0.444 |
| Midline shift | 1 | 1 | 1.000 | 1 | 1.000 |

### Results summary paragraph

Fifteen automated research drafts were compared with the matching radiologist reports after generation, without using those reports as model input. Every named draft contained the 11 required sections and copied all tumor-component volumes exactly. Mean named-report length was 1,085 words, compared with 161 words in the radiologist reports. Location F1 was 0.669, radiologist-feature recall was 0.775, and no report reversed left and right. A second concise all-section report, written locally from the named draft, reduced mean Findings length from 289 words to 58 words, close to the radiologist Findings mean of 54 words, and increased Findings ROUGE-1 F1 from 0.230 to 0.395. Concise feature recall was 0.718, because shortening removed some named-report statements. Hydrocephalus remained the least consistently recovered feature in both products. These metrics support feasibility of structured draft generation and do not establish clinical equivalence to expert reporting.

### Example report in tabular form: BraTSPED_00032

The paragraph above reports cohort-level metrics. Table 5 shows one class-ensemble report, BraTSPED_00032, section by section. This case was chosen because laterality agreed, all six volumes matched the case summary, and every radiologist-stated Findings feature was recovered with the same polarity. The table is an illustration of report content. It is not a substitute for the cohort metrics in Tables 3 and 4.

For this case, named Findings ROUGE-L F1 was 0.143, location F1 was 0.800, laterality agreed, radiologist-feature recall was 1.000, and volume exact match was 6/6. The concise Findings recovered the same radiologist-stated features.

**Table 5. BraTSPED_00032 generated report compared with the radiologist report.**

| Report section | Radiologist report | Named report | Concise report | Agreement note |
|---|---|---|---|---|
| Examination and available data | Not listed as a separate section | T1n, T1c, T2w, and T2-FLAIR supplied | Same four sequences | Generated reports add the sequence inventory |
| Findings: site and laterality | Right parieto-occipital intra-axial lesion | Right parieto-occipital deep white-matter mass; centroid +26.31 mm to the right of midline | Right parieto-occipital deep white-matter mass | Agree |
| Findings: composition | Mixed solid and cystic components; central necrotic cystic areas | Thick nodular peripheral wall around a central necrotic or cystic core | Cystic or necrotic components present | Agree |
| Findings: enhancement | Peripheral and nodular internal enhancement | Thick circumferential rim-like enhancement after T1n–T1c comparison; central cavity non-enhancing | Rim enhancement | Agree on enhancement; named wording is more specific |
| Findings: edema | Mild surrounding vasogenic edema | Extensive perilesional FLAIR hyperintensity in the right parietal and occipital white matter | Surrounding edema present | Both present; named report describes greater extent |
| Findings: mass effect | Compression and near-complete obliteration of the right occipital horn | Compression and mild effacement of the right occipital horn and posterior ventricular body | Ventricular mass effect | Both present; named report describes milder ventricular effect |
| Findings: hemorrhage | No convincing intralesional hemorrhage | No macrohemorrhage on T1n; microhemorrhage not assessable without SWI/T2* | No hemorrhage | Agree on macroscopic hemorrhage |
| Impression | Imaging features highly suggestive of a pediatric high-grade glioma | Right parieto-occipital rim-enhancing mass with necrosis, edema, and occipital-horn compression; differential includes pediatric high-grade glioma | Same principal impression, shortened | Agree on principal diagnosis direction |
| Type | Intra-axial supratentorial infiltrative glial tumor | High-grade neuroepithelial/glial neoplasm spectrum, labeled as radiologic impression | Same provisional type | Both provisional; generated type is more specific |
| Characterization | Large heterogeneous solid-cystic mass with necrosis, peripheral and nodular enhancement, infiltrative margins, and marked ventricular compression | Right parieto-occipital location; solid-cystic/necrotic architecture; thick peripheral enhancement; edema and occipital-horn effacement | Right parieto-occipital location; solid-cystic/necrotic architecture | Agree |
| Grade | WHO Grade IV, radiologic impression | Higher-grade imaging estimate; WHO grade withheld | Higher-grade imaging estimate; WHO grade withheld | Direction agrees; generated reports do not assign a WHO grade |
| Quantitative measurements | Not reported | ET 7.391 mL, NET 50.126 mL, CC 0.059 mL, ED 7.261 mL, TC 57.576 mL, WT 64.837 mL | Same six volumes | Generated reports add exact mask-derived volumes |
| Anatomical overlap | Not reported | Leading WT overlap with right cerebral white matter, 8.946 mL | Same leading overlap | Generated reports add atlas overlap; left entorhinal and lingual labels require review |
| Summary | Right parieto-occipital enhancing solid-cystic mass with necrosis and ventricular compression, consistent with pediatric high-grade glioma | Right parieto-occipital rim-enhancing necrotic mass with edema and occipital-horn compression; favors high-grade pediatric neuroepithelial neoplasm | Same principal summary | Agree |
| Any other | Possible glioblastoma, diffuse hemispheric glioma, or high-grade astrocytoma; molecular correlation recommended | Differential includes high-grade glioma, embryonal tumor, or abscess; tissue and molecular correlation recommended | Same differential direction | Both request tissue diagnosis; generated reports do not assert molecular results |
| Review checklist | Not reported | Verify laterality, DWI/ADC, SWI/T2*, spine screening, and mask boundaries | Verify laterality, DWI/ADC, SWI/T2*, and spine screening | Generated reports add review items |
