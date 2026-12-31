# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00029  
**Status:** Automated research draft; requires qualified radiologist review.

## 1. Examination and available data
- Native T1-weighted (T1n)
- Post-contrast T1-weighted (T1c)
- T2-weighted (T2w)
- T2-FLAIR (T2f)

## 2. Findings
- **Lesion Location and Laterality:** Centered within the left thalamus (left deep nuclear region), with spatial extent into the left thalamo-capsular junction and adjacent left cerebral white matter. The lesion centroid is offset -9.26 mm to the left of the anatomical midline, confirmed by burned-in directional markers.
- **Morphology and Margins:** Rounded, solid-cystic mass with well-demarcated outer margins and a central non-enhancing fluid cavity.
- **Sequence-Specific Signal Characteristics:**
  - **T1n:** Intrinsic signal is predominantly hypointense to isointense relative to adjacent normal deep gray matter. No focal intrinsic T1 hyperintensity suggestive of acute blood products or dense calcification is identified prior to contrast administration.
  - **T1c:** Comparison of pre-contrast T1n with post-contrast T1c images confirms clear contrast uptake. The mass demonstrates a prominent, thick, irregular peripheral ring and nodular enhancement surrounding a central non-enhancing core.
  - **T2w:** The mass displays high signal intensity with a markedly hyperintense central region corresponding to the non-enhancing core seen on T1c.
  - **T2f:** Markedly hyperintense signal within the primary left thalamic mass, sharply delineated from adjacent neural structures.
- **Hemorrhage:** No convincing T1-hyperintense blood products are identified on native T1n images. Microhemorrhage or subtle blood degradation products cannot be fully excluded due to the absence of susceptibility-weighted sequences (SWI/T2*).
- **Surrounding Edema:** Perilesional vasogenic edema is minimal to absent; T2-FLAIR hyperintensity is largely restricted to the mass itself without significant extension into surrounding lobar white matter (model-derived edema volume: 0.000 mL).
- **Mass Effect and Ventricular System:** Mild local mass effect with compression of the left lateral ventricle body/floor and the left lateral wall of the third ventricle. No trapped ventricular horns, frank obstructive hydrocephalus, or significant subfalcine midline shift are identified on the available images.

## 3. Impression
1. Well-circumscribed, solid-cystic mass centered in the left thalamus displaying a thick, irregular peripheral ring and nodular pattern of enhancement surrounding a central non-enhancing/cystic cavity, with minimal to absent surrounding vasogenic edema.
2. In a pediatric presentation, differential diagnoses for a deep midline/thalamic solid-cystic ring-enhancing lesion include diffuse midline glioma (e.g., H3-altered), thalamic pilocytic astrocytoma, or other pediatric glial/glioneuronal neoplasms. Definitive diagnosis requires histopathological and molecular characterization.

## 4. Type
Thalamic solid-cystic, peripheral ring-enhancing mass (radiologic impression, not histopathologic diagnosis).

## 5. Characterization
- **Location:** Deep-seated, centered in the left thalamus / left thalamo-capsular region.
- **Circumscription:** Well-demarcated outer margins.
- **Structure:** Mixed solid-cystic mass with a central fluid-intensity core.
- **Signal:** T1 hypointense-to-isointense, T2/FLAIR hyperintense.
- **Enhancement:** Heterogeneous, thick peripheral ring and nodular enhancement.
- **Edema / Mass Effect:** Minimal perilesional edema; mild local mass effect on the left lateral and third ventricles.

## 6. Grade
Radiological grade cannot be estimated. Features indicative of high radiological grade (such as marked vasogenic edema and aggressive/infiltrative margins) are absent; perilesional edema is absent (0.000 mL) and margins are well-demarcated. Contrast enhancement alone cannot be used to infer high radiological grade.

## 7. Summary
Solid-cystic mass centered in the left thalamus exhibiting thick peripheral ring and nodular enhancement around a central non-enhancing core, with minimal perilesional edema and mild local mass effect on adjacent ventricles. The imaging pattern is suspicious for a pediatric glial or glioneuronal tumor, requiring histopathological and molecular correlation.

## 8. Any other
- **Differential Diagnoses:** Diffuse midline glioma (e.g., H3-altered), thalamic pilocytic astrocytoma, or glioneuronal neoplasm (provisional considerations; pending tissue testing).
- **Reference-Report Comparison:** Not assessable (no radiologist reference report was supplied for comparison).
- **Pathology / Molecular Correlation:** Histopathological examination and molecular testing (e.g., H3 K27 status) are recommended for definitive classification.

## 9. Tumor segmentation and quantitative measurements

| Segmentation Component | Voxel Count | Volume (mm³) | Volume (mL) |
| :--- | :--- | :--- | :--- |
| **Enhancing Tumor (ET, label 1)** | 4,288 | 4,288.0 | 4.288 |
| **Non-Enhancing Tumor (NET, label 2)** | 6,381 | 6,381.0 | 6.381 |
| **Cystic Component (CC, label 3)** | 1,235 | 1,235.0 | 1.235 |
| **Perilesional Edema (ED, label 4)** | 0 | 0.0 | 0.000 |
| **Tumor Core (TC, labels 1+2+3)** | 11,904 | 11,904.0 | 11.904 |
| **Whole Tumor (WT, labels 1+2+3+4)** | 11,904 | 11,904.0 | 11.904 |

*All quantitative measurements are model-derived automated segmentations. Perilesional edema (ED) is absent (0.000 mL). Composite totals (TC and WT) reflect component unions and are not additive.*

## 10. Anatomical distribution / spatial overlap
Top model-predicted anatomical region spatial overlaps for Whole Tumor (WT volume: 11.904 mL):
- **Left thalamus:** 6.484 mL overlap (54.47% of total tumor volume; occupies 76.93% of left thalamic anatomical region volume).
- **Left cerebral white matter:** 3.628 mL overlap (30.48% of total tumor volume; occupies 1.64% of left cerebral white matter volume).
- **Left lateral ventricle:** 0.608 mL overlap (5.11% of total tumor volume; occupies 11.84% of left lateral ventricle volume).
- **CSF:** 0.558 mL overlap (4.69% of total tumor volume; occupies 0.34% of CSF space).
- **Left ventral DC:** 0.219 mL overlap (1.84% of total tumor volume; occupies 5.35% of left ventral DC volume).

*Hemispheric Distribution:* Tumor overlap is localized predominantly to the left hemisphere (11.08 mL, 93.1% of WT).  
*Interpretation Note:* Spatial overlap reflects voxel-wise spatial correspondence on atlas co-registration and does not establish histological tissue invasion or destruction.

## 11. Image, segmentation, and anatomical QC
- **SynthSeg Regional QC Scores:** General white matter (0.7960), general gray matter (0.6476), general CSF (0.6609), cerebellum (0.8607), brainstem (0.8180), thalamus (0.8145), putamen+pallidum (0.8041), hippocampus+amygdala (0.7847).
- **Quality Observation:** Scores represent technical image segmentation consistency and atlas alignment quality, not clinical diagnostic confidence.
- **Overlay Alignment:** High visual agreement between automated overlay boundaries (ET, NET, CC) and structural anatomical boundaries on T1c and T2-FLAIR sequences.

## 12. Limitations and data discrepancies
- Patient age, sex, and clinical presentation were not provided.
- Absence of susceptibility-weighted imaging (SWI/T2*) limits full assessment of microhemorrhage or intratumoral calcification.
- Absence of diffusion-weighted imaging (DWI/ADC) limits microstructural evaluation of cellular density within the enhancing component.
- No reference radiologist report was supplied for direct comparative evaluation.

## 13. Review checklist
- [ ] Confirm lesion epicenter in left thalamus and assess exact relationship/margin relative to the internal capsule and upper midbrain.
- [ ] Verify complete absence of surrounding T2-FLAIR vasogenic edema.
- [ ] Confirm non-enhancing fluid cavity (CC) contours on T1c and T2w multiplanar images.
- [ ] Review full DICOM series for SWI/DWI sequences if available in clinical archive.