# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00017  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
- T1-weighted native (T1n)
- T1-weighted post-contrast (T1c)
- T2-weighted (T2w)
- T2-FLAIR (T2f)

---

## 2. Findings
- **Location and Laterality:** A large intra-axial mass is centered in the right temporal lobe, as confirmed on original MRI images with burned-in orientation markers and spatial reference coordinates (centroid offset 36.25 mm to the right of midline). The lesion involves the cortical-subcortical temporal gyri (superior, middle, and inferior temporal regions) and extends into the right deep cerebral white matter.
- **Morphology and Margins:** The lesion presents as a large, heterogeneously lobulated intra-axial mass with peripheral margins.
- **Sequence-Specific Signal:** On native T1-weighted images (T1n), the mass appears heterogeneously hypointense to isointense relative to surrounding grey matter. On T2-weighted (T2w) and T2-FLAIR (T2f) sequences, the mass demonstrates signal heterogeneity with hyperintense central loculated areas and partial FLAIR fluid suppression centrally.
- **Enhancement Pattern:** Direct comparison between native T1n and post-contrast T1c images demonstrates thick, nodular, irregular peripheral rim-like contrast enhancement surrounding a non-enhancing central core. Multiplanar reformats confirm the three-dimensional rim-enhancing architecture.
- **Solid, Cystic, or Necrotic Appearance:** A solid component is represented by the thick, nodular enhancing peripheral rim and non-enhancing solid wall. A non-enhancing T1-hypointense, T2-hyperintense central core is present.
- **Hemorrhage:** Comparison of T1n and T1c shows no evidence of intrinsic high T1 signal within the lesion to suggest acute macroscopic hemorrhage on visible slices. Susceptibility-weighted imaging (SWI/T2*) is not available to assess microhemorrhage.
- **Surrounding Edema:** Perilesional T2-FLAIR hyperintensity extends into the subcortical and deep white matter of the right temporal and parietal lobes, consistent with vasogenic edema.
- **Mass Effect and Ventricular/Cisternal Effects:** The mass exerts local compressive mass effect resulting in effacement of adjacent right temporal sulci and partial compression of the temporal horn of the right lateral ventricle. Extrinsic mass effect is visible on the adjacent right ambient and suprasellar cisterns.
- **Midline Shift and Hydrocephalus:** The septum pellucidum remains near the midline without significant leftward shift. No obstructive hydrocephalus is identified.

---

## 3. Impression
1. Large, heterogeneously lobulated intra-axial mass centered within the right temporal lobe displaying thick, nodular rim enhancement, central fluid/non-enhancing components, and surrounding white matter T2-FLAIR signal abnormality.
2. Local mass effect with effacement of adjacent temporal sulci and compression of the right temporal horn, without significant midline shift.
3. The imaging pattern is suspicious for an intra-axial pediatric neuroepithelial/glial neoplasm. Histopathological and molecular correlation is required.

---

## 4. Type
Right temporal intra-axial neoplasm (radiologic impression, not histopathologic diagnosis).

---

## 5. Characterization
- **Location:** Cortical-subcortical and deep white matter of the right temporal lobe.
- **Circumscription:** Irregular peripheral enhancement with perilesional edema boundaries.
- **Structure:** Mixed solid and non-enhancing central architecture.
- **Signal Characteristics:** T1-hypointense/isointense core and rim, T2/FLAIR hyperintense central fluid and surrounding white matter signal.
- **Enhancement:** Prominent, thick, nodular peripheral rim-like enhancement on T1c.
- **Edema and Mass Effect:** Right temporal and parieto-temporal perilesional white matter edema with mass effect on the right temporal horn and local cisterns.

---

## 6. Grade
Radiological grade cannot be estimated based on imaging features alone. Definitive WHO CNS grade determination requires histopathological and molecular correlation.

---

## 7. Tumor segmentation and quantitative measurements

| Segmentation Component | Voxel Count | Volume (mm³) | Volume (mL) |
| :--- | :--- | :--- | :--- |
| **Enhancing Tumor (ET, label 1)** | 6,631 | 6,631.0 | 6.631 |
| **Non-Enhancing Tumor (NET, label 2)** | 36,166 | 36,166.0 | 36.166 |
| **Cystic Cavity (CC, label 3)** | 1,692 | 1,692.0 | 1.692 |
| **Peritumoral Edema (ED, label 4)** | 28,678 | 28,678.0 | 28.678 |
| **Tumor Core (TC, labels 1+2+3)** | 44,489 | 44,489.0 | 44.489 |
| **Whole Tumor (WT, labels 1+2+3+4)** | 73,167 | 73,167.0 | 73.167 |

*Note: Component volumes are model-derived automated segmentations. TC and WT represent composite totals and are not additive components.*

---

## 8. Anatomical distribution / spatial overlap
Top automated spatial overlaps for Whole Tumor (WT volume = 73.167 mL):
- **Right cerebral white matter:** 16.279 mL overlap (22.25% of tumor volume; overlaps 7.04% of region volume)
- **CSF spaces:** 11.608 mL overlap (15.87% of tumor volume; overlaps 6.05% of region volume)
- **Superior temporal gyrus (`ctx-rh-superiortemporal`):** 8.030 mL overlap (10.97% of tumor volume; overlaps 43.44% of region volume)
- **Inferior temporal gyrus (`ctx-rh-inferiortemporal`):** 4.848 mL overlap (6.63% of tumor volume; overlaps 30.32% of region volume)
- **Middle temporal gyrus (`ctx-rh-middletemporal`):** 3.890 mL overlap (5.32% of tumor volume; overlaps 43.40% of region volume)

*Spatial overlap reflects computational intersection on the T1 reference grid and does not constitute histopathological proof of tumor invasion or tissue destruction.*

---

## 9. Image, segmentation, and anatomical QC
- **SynthSeg Regional QC Scores:**
  - Cerebellum: 0.8456
  - Brainstem: 0.8234
  - Thalamus: 0.7981
  - Putamen + Pallidum: 0.7892
  - General white matter: 0.7880
  - General CSF: 0.7204
  - General grey matter: 0.6634
  - Hippocampus + Amygdala: 0.6527
- **Technical Note:** QC metrics describe technical automated segmentation reliability and registration quality; they do not represent diagnostic confidence or clinical certainty.

---

## 10. Limitations and data discrepancies
- Patient age, sex, clinical presentation, and history were not supplied.
- Absence of dedicated SWI/T2* gradient sequences prevents definitive assessment of microhemorrhage or intratumoral calcification.
- Reconstruction anisotropy is present on multiplanar sagittal and coronal T1c reformats.
- Differentiation between non-enhancing tumor core (NET) and surrounding vasogenic edema (ED) on conventional T2-FLAIR imaging cannot be confirmed without histopathological sampling.

---

## 11. Summary
Large, solid intra-axial mass centered in the right temporal lobe exhibiting thick nodular rim enhancement, central non-enhancing change, and surrounding white matter FLAIR hyperintensity causing local mass effect on the right lateral ventricle. Findings are suspicious for a pediatric neuroepithelial neoplasm, requiring tissue diagnosis and integrated molecular classification.

---

## 12. Review checklist
- [ ] Confirm lesion laterality (right temporal lobe) on original DICOM headers and burned-in image markers.
- [ ] Verify boundary between the medial tumor wall and adjacent deep grey structures (basal ganglia, thalamus) and ambient/suprasellar cisterns.
- [ ] Review automated ET, NET, and ED model mask overlays against native T1, T1c, and T2-FLAIR sequences for accurate delineation.
- [ ] Evaluate potential minor effacement of adjacent optic tracts or temporal horn compression.

---

## 13. Any other
- **Differential Diagnoses:** Pediatric neuroepithelial or glial neoplasm.
- **Reference-Report Comparison:** Not assessable (no radiologist reference report was supplied).
- **Clinical / Molecular Correlation:** Histopathological examination with molecular testing (such as histone mutation status, IDH mutation status, and BRAF alterations) is required for definitive characterization.
- **Imaging Caveats:** Absence of susceptibility-weighted sequences (SWI/T2*) limits evaluation for microhemorrhage or calcification.
