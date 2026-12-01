# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00002  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
- **MRI Sequences Available:** 
  - T1-weighted native (T1n)
  - T1-weighted post-contrast (T1c)
  - T2-weighted FLAIR (T2f)
  - T2-weighted (T2w)
- **Derived Automated Outputs:**
  - Tumor segmentation masks: Enhancing Tumor (ET), Non-Enhancing Tumor (NET), Cavity/Cystic Component (CC), Peritumoral Edema (ED), Tumor Core (TC), Whole Tumor (WT).
  - Multiplanar multi-sequence visual overlays.
  - Automated anatomical segmentation (SynthSeg) and spatial overlap summaries.
  - Regional SynthSeg Quality Control (QC) metrics.
- **Demographics & Clinical Data:** Not provided in the supplied dataset.

---

## 2. Findings
- **Lesion Location and Morphology:** 
  A focal, relatively well-circumscribed, round-to-oval mass is centered in the left deep gray matter, primarily involving the left thalamus. The margins appear relatively demarcated from the surrounding brain parenchyma on T2-weighted sequences.
- **Signal Characteristics:**
  - **T1n:** Predominantly hypointense relative to adjacent normal deep gray matter and cerebral white matter.
  - **T1c:** Demonstrates heterogeneous signal intensity with central regions of patchy hyperintensity (internal contrast enhancement) surrounded by a peripheral non-enhancing rim.
  - **T2w / T2f:** Diffusely hyperintense throughout the solid lesion expanse.
- **Surrounding Edema:** 
  No significant surrounding T2/FLAIR hyperintensity is identified within the adjacent cerebral white matter on the original MRI images. The automated model assigned a minimal volume of 0.017 mL (17 voxels) to peritumoral edema (ED), localized near the superolateral ventricular border on axial slice 99; visually, this represents minor tissue-boundary segmentation noise rather than true parenchymal vasogenic edema.
- **Mass Effect and Ventricular Effects:** 
  The mass expands the left thalamic region, resulting in mild-to-moderate mass effect. There is rightward displacement of the third ventricle and compression of the left lateral ventricle, with mild secondary upstream prominence of the lateral ventricles.
- **Cystic / Necrotic Components:** 
  No automated cavity/cystic component is present (CC volume = 0.000 mL).

---

## 3. Impression
1. Focal, well-demarcated solid mass centered in the left thalamus featuring central patchy T1 post-contrast enhancement, internal T2/FLAIR hyperintensity, and an absence of significant surrounding vasogenic edema.
2. Local mass effect with displacement of the third ventricle to the right and compression of the left lateral ventricle.
3. The automated peritumoral edema (ED) segmentation of 0.017 mL appears to be a trivial boundary artifact requiring radiologist confirmation.
4. Imaging features suggest a deep cerebral neuro-epithelial neoplasm (e.g., thalamic glioma). Histopathologic and molecular correlation is required for definitive diagnosis.

---

## 4. Type
**Provisional Radiologic Category:** Deep cerebral / thalamic neuro-epithelial tumor (radiologic impression, not histopathologic diagnosis).

---

## 5. Characterization
- **Location:** Deep gray matter (left thalamus).
- **Circumscription:** Well-circumscribed, round-to-oval.
- **Composition:** Solid mass with central patchy enhancement and non-enhancing outer solid tissue; non-cystic (CC = 0.0 mL).
- **Signal Properties:** T1 hypointense, T2/FLAIR hyperintense.
- **Enhancement:** Internal patchy T1 hyperintensity.
- **Edema / Mass Effect:** No significant parenchymal vasogenic edema; moderate mass effect on the third ventricle and left lateral ventricle.

---

## 6. Grade
**Status:** Not determined; requires pathology/molecular correlation.  
*Note:* MRI appearance and automated segmentation metrics cannot establish a WHO histological or molecular grade.

---

## 7. Summary
Left thalamic expansive solid mass demonstrating central patchy T1 contrast enhancement, internal T2/FLAIR hyperintensity, and local mass effect on the third ventricle without significant surrounding vasogenic edema. Human expert review and tissue-based diagnostic correlation are necessary.

---

## 8. Any other
- **Differential Considerations:** Deep pediatric neuro-epithelial tumors, including thalamic astrocytoma / glioma (low-grade vs. high-grade).
- **Reference Report Comparison:** No authorial radiologist reference report was supplied for comparison.
- **Molecular / Pathologic Correlation:** Formal histological diagnosis and molecular characterization (e.g., histone alteration status where clinically relevant for thalamic lesions) are recommended.
- **Methodological Note:** Quantitative volume and anatomical overlap metrics are derived from automated models and do not indicate microscopic invasion or infiltration.

---

## 9. Tumor segmentation and quantitative measurements

*All values below are automated model-derived predictions.*

| Segmentation Component | Voxel Count | Volume (mm³) | Volume (mL) |
| :--- | :--- | :--- | :--- |
| **ET** (Enhancing Tumor, Label 1) | 3,316 | 3,316.0 | 3.316 |
| **NET** (Non-Enhancing Tumor, Label 2) | 14,164 | 14,164.0 | 14.164 |
| **CC** (Cavity / Cystic, Label 3) | 0 | 0.0 | 0.000 *(Absent)* |
| **ED** (Peritumoral Edema, Label 4) | 17 | 17.0 | 0.017 |
| **TC** (Tumor Core, Labels 1+2+3) | 17,480 | 17,480.0 | 17.480 |
| **WT** (Whole Tumor, Labels 1+2+3+4) | 17,497 | 17,497.0 | 17.497 |

*Note: TC and WT are composite totals and must not be added to individual components.*

---

## 10. Anatomical distribution / spatial overlap

*Spatial overlap reflects voxel intersection on resampled atlas grids and does not imply tissue destruction or histological invasion.*

### Top Anatomical Overlaps for Whole Tumor (WT = 17.497 mL)
- **Left Thalamus:** 11.567 mL overlap (66.1085% of WT volume; occupies 95.8088% of structure volume)
- **Left Cerebral White Matter:** 2.488 mL overlap (14.2196% of WT volume; occupies 1.5445% of structure volume)
- **Left Ventral DC:** 1.694 mL overlap (9.6817% of WT volume; occupies 35.8670% of structure volume)
- **Brain-stem:** 0.962 mL overlap (5.4981% of WT volume; occupies 5.5540% of structure volume)
- **3rd Ventricle:** 0.345 mL overlap (1.9718% of WT volume; occupies 21.3755% of structure volume)

### Top Anatomical Overlaps for Tumor Core (TC = 17.480 mL)
- **Left Thalamus:** 11.564 mL overlap (66.1556% of TC volume; occupies 95.7840% of structure volume)
- **Left Cerebral White Matter:** 2.477 mL overlap (14.1705% of TC volume; occupies 1.5376% of structure volume)
- **Left Ventral DC:** 1.694 mL overlap (9.6911% of TC volume; occupies 35.8670% of structure volume)
- **Brain-stem:** 0.962 mL overlap (5.5034% of TC volume; occupies 5.5540% of structure volume)
- **3rd Ventricle:** 0.345 mL overlap (1.9737% of TC volume; occupies 21.3755% of structure volume)

### Top Anatomical Overlaps for Enhancing Tumor (ET = 3.316 mL)
- **Left Thalamus:** 3.265 mL overlap (98.4620% of ET volume; occupies 27.0438% of structure volume)
- **Left Ventral DC:** 0.028 mL overlap (0.8444% of ET volume; occupies 0.5928% of structure volume)
- **Left Cerebral White Matter:** 0.010 mL overlap (0.3016% of ET volume; occupies 0.0062% of structure volume)
- **3rd Ventricle:** 0.008 mL overlap (0.2413% of ET volume; occupies 0.4957% of structure volume)
- **Brain-stem:** 0.004 mL overlap (0.1206% of ET volume; occupies 0.0231% of structure volume)

### Top Anatomical Overlaps for Non-Enhancing Tumor (NET = 14.164 mL)
- **Left Thalamus:** 8.299 mL overlap (58.5922% of NET volume; occupies 68.7402% of structure volume)
- **Left Cerebral White Matter:** 2.467 mL overlap (17.4174% of NET volume; occupies 1.5314% of structure volume)
- **Left Ventral DC:** 1.666 mL overlap (11.7622% of NET volume; occupies 35.2742% of structure volume)
- **Brain-stem:** 0.958 mL overlap (6.7636% of NET volume; occupies 5.5309% of structure volume)
- **3rd Ventricle:** 0.337 mL overlap (2.3793% of NET volume; occupies 20.8798% of structure volume)

---

## 11. Image, segmentation, and anatomical QC
- **Grid & Alignment Quality:** Native T1 grid shape is 240 × 240 × 155 with isotropic 1.0 mm³ voxel spacing. Alignment across all four sequences (T1n, T1c, T2w, T2f) is consistent.
- **SynthSeg Regional Quality Control Scores:**
  - General White Matter: 0.7837
  - General Grey Matter: 0.6801
  - General CSF: 0.9062
  - Cerebellum: 0.8841
  - Brainstem: 0.8672
  - Thalamus: 0.8725
  - Putamen + Pallidum: 0.8575
  - Hippocampus + Amygdala: 0.7804  
  *(Scores evaluate technical segmentation fit, not diagnostic confidence).*
- **Segmentation Limitations:** The tiny ED volume (17 voxels, 0.017 mL) represents thresholding/boundary noise at the margin of the lateral ventricle rather than true edema.

---

## 12. Limitations and data discrepancies
- **Clinical/Demographic Data:** No age, sex, clinical symptoms, or prior treatment history provided.
- **Discrepancy:** The 17-voxel ED segmentation label does not correspond to any visually identifiable peritumoral T2-FLAIR signal abnormality on the original MRI scans.
- **Anatomical Overlap Distortion:** Automated atlas boundaries are subject to distortion by mass effect exerted by the thalamic mass.

---

## 13. Review checklist
- [ ] **ED Label Verification:** Confirm that the 17-voxel (0.017 mL) ED segmentation label is artifactual edge noise.
- [ ] **Enhancement Delineation:** Verify the degree and exact boundary of central T1 post-contrast enhancement (ET volume = 3.316 mL).
- [ ] **Ventricular Assessment:** Assess the extent of third ventricle displacement and potential cerebral aqueduct compression.
- [ ] **Brainstem Boundary:** Confirm whether the 0.962 mL spatial overlap with the superior brainstem represents mass effect displacement vs. contiguous tumor extension.
- [ ] **Tissue Correlation:** Correlate imaging observations with pathology results when available.