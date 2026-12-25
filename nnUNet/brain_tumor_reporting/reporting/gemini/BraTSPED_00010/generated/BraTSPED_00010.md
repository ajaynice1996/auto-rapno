# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00010  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
- Pre-contrast T1-weighted (T1n)
- Post-contrast T1-weighted (T1c)
- T2-weighted (T2w)
- T2-FLAIR (T2f)

---

## 2. Findings
- **Lesion Location and Extent:** A large, expansile intra-axial mass is centered in the deep central brain structures, prominently involving the bilateral thalami with left-sided predominance. The lesion extends superiorly into the left thalamocortical and periventricular white matter and caudally toward the pontomesencephalic/midbrain region.
- **Morphology and Margins:** The lesion is mass-forming, expansive, and infiltrative in appearance with ill-defined peripheral margins.
- **Signal Characteristics:**
  - **T1n:** Predominantly hypointense to isointense relative to adjacent cerebral cortex.
  - **T2w & T2f:** Diffusely and markedly hyperintense with mild internal signal heterogeneity occupying a large deep central volume.
- **Enhancement Pattern:** On post-contrast T1-weighted images (T1c), the overall lesion demonstrates minimal to absent enhancement across most of its volume. Faint, subtle, non-uniform internal enhancement foci are noted centrally/near the midline.
- **Mass Effect and Ventricular System:** Substantial mass effect is demonstrated, resulting in effacement of the third ventricle and compression of the left lateral ventricle body. The right lateral ventricle is dilated. The ambient and perimesencephalic cisterns demonstrate bilateral crowding. No significant horizontal midline shift of the septum pellucidum is specified beyond regional structural displacement.
- **Associated / Calvarial Findings:** A post-operative calvarial defect with localized signal distortion is present in the left parieto-occipital cranial vault.

---

## 3. Impression
1. Large expansile deep central intra-axial mass centered in the thalami (left greater than right) with midbrain and periventricular extension, characterized by extensive T2/FLAIR hyperintensity, T1 hypointensity/isointensity, and predominantly non-enhancing features with subtle focal internal enhancement.
2. Significant local mass effect with third ventricular effacement, compression of the left lateral ventricle, right lateral ventricular enlargement, and cistern crowding.
3. Left parieto-occipital calvarial defect, consistent with prior surgical intervention.

*Provisional Radiologic Differential:* Imaging characteristics are suggestive of a deep-seated gliomatous lesion (e.g., thalamic/thalamo-brainstem glioma spectrum). However, the imaging appearance is non-specific, and histopathological and molecular testing are required for definitive diagnosis.

---

## 4. Type
**Provisional Radiologic Lesion Category/Type:** Deep central intra-axial expansile lesion (thalamic-brainstem / bi-thalamic phenotype).  
*(Radiologic impression, not histopathologic diagnosis)*

---

## 5. Characterization
- **Location:** Deep central brain structures, bi-thalamic (left-dominant), with midbrain and left thalamocortical/periventricular involvement.
- **Circumscription:** Infiltrative-appearing with ill-defined margins.
- **Solid/Cystic/Necrotic Appearance:** Expansile T2-hyperintense mass without large fluid-fluid cystic or grossly necrotic cavities.
- **Signal & Enhancement:** T1 hypointense to isointense, T2/FLAIR markedly hyperintense, low-enhancing / predominantly non-enhancing with faint central post-contrast foci.
- **Edema / Mass Effect:** Marked mass effect effacing the third ventricle, compressing the left lateral ventricle, expanding the right lateral ventricle, and crowding midbrain cisterns.

---

## 6. Grade
Radiological grade cannot be reliably estimated from the available imaging data.

*The extensive expansile central T2/FLAIR abnormality with minimal contrast enhancement in a deep bi-thalamic location presents an indeterminate imaging phenotype. While mass effect and deep structural involvement can accompany aggressive lesions, the absence of prominent necrosis or ring enhancement limits definitive imaging-based grading without histopathological and molecular confirmation.*

---

## 7. Tumor segmentation and quantitative measurements
The following volumetric measurements are derived from automated model predictions:

| Component | Segmentation Label | Volume (mL) | Voxel Count |
| :--- | :--- | :--- | :--- |
| **ET** (Enhancing Tumor) | Label 1 | 5.680 | 5,680 |
| **NET** (Non-Enhancing Tumor) | Label 2 | 101.330 | 101,330 |
| **CC** (Cavity Component) | Label 3 | 0.038 | 38 |
| **ED** (Peritumoral Edema) | Label 4 | 0.000 | 0 |
| **TC** (Tumor Core) | Union of 1, 2, 3 | 107.048 | 107,048 |
| **WT** (Whole Tumor) | Union of 1, 2, 3, 4 | 107.048 | 107,048 |

*Note: The peritumoral edema (ED) component volume is measured at 0.0 mL (0 voxels). TC and WT volumes are composite totals (107.048 mL) and must not be added to individual component values.*

---

## 8. Anatomical distribution / spatial overlap
Automated atlas overlap analysis on the reference T1 grid demonstrates spatial correspondence between the predicted tumor volumes and adjacent anatomical labels:

- **Whole Tumor (WT / TC - 107.048 mL total):**
  - **Left thalamus:** 28.158 mL overlap (26.30% of total tumor volume; occupies 99.26% of left thalamic atlas volume).
  - **Left cerebral white matter:** 19.567 mL overlap (18.28% of total tumor volume; occupies 6.67% of left cerebral white matter).
  - **Right thalamus:** 15.655 mL overlap (14.62% of total tumor volume; occupies 87.91% of right thalamic atlas volume).
  - **Left lateral ventricle:** 8.272 mL overlap (7.73% of total tumor volume; occupies 24.56% of left lateral ventricle region).
  - **Right lateral ventricle:** 7.094 mL overlap (6.63% of total tumor volume; occupies 16.25% of right lateral ventricle region).

- **Enhancing Tumor (ET - 5.680 mL total):**
  - **Right thalamus:** 1.619 mL (28.50% of ET volume).
  - **CSF space:** 1.494 mL (26.30% of ET volume).
  - **Left thalamus:** 0.847 mL (14.91% of ET volume).
  - **Third ventricle:** 0.428 mL (7.54% of ET volume).
  - **Left cerebral white matter:** 0.326 mL (5.74% of ET volume).

- **Cavity Component (CC - 0.038 mL total):**
  - **Third ventricle:** 0.032 mL (84.21% of CC volume).

*Note: Spatial overlap metrics represent computational proximity and region alignment; they do not establish histological tissue invasion or infiltration.*

---

## 9. Image, segmentation, and anatomical QC
- **Image Quality & Artifacts:** Susceptibility/signal distortion artifact is present in the left parieto-occipital region corresponding to the calvarial defect.
- **Segmentation Limits:** The small CC prediction (38 voxels / 0.038 mL) is near spatial resolution limits and requires manual inspection to differentiate true small cavitary change from partial volume averaging.
- **Anatomical Alignment:** Anatomical region percentages reflect automated atlas mapping and may be influenced by tumor mass effect and brain distortion.

---

## 10. Limitations and data discrepancies
- **Demographics & Clinical Data:** Patient age, sex, clinical presentation, and history are not provided.
- **Pathology / Molecular Status:** No tissue pathology or molecular biomarker data were supplied.
- **Imaging Limitations:** Dynamic susceptibility contrast (DSC) perfusion, MR spectroscopy, and diffusion-weighted imaging (DWI) were not supplied.

---

## 11. Summary
Expansile, T2/FLAIR-hyperintense deep intra-axial mass centered in the bilateral thalami (left > right) with midbrain extension, demonstrating marked mass effect on the third and lateral ventricles with predominantly non-enhancing signal characteristics.

---

## 12. Review checklist
- [ ] Confirm degree of third ventricular effacement and evaluate for subtle aqueductal compression or hydrocephalus.
- [ ] Verify whether focal central enhancement (ET label, 5.68 mL) represents true pathological tumor enhancement versus adjacent vasculature or ventricular choroid plexus.
- [ ] Manually inspect the 38-voxel (0.038 mL) CC component to rule out partial volume artifact.
- [ ] Assess the extent of the left parieto-occipital calvarial defect and associated surgical alterations.

---

## 13. Any other
- **Differential Diagnoses:** Thalamic / thalamo-brainstem glioma (e.g., diffuse midline glioma spectrum), low-to-intermediate grade astrocytoma, or other deep infiltrative glial neoplasms.
- **Reference Report Comparison:** Not supplied / not assessable.
- **Clinical Correlation:** Histopathological examination and molecular testing (including IDH, H3 K27M, and histone alterations) are necessary for definitive classification.
- **Review Items:** Radiologist verification of third ventricular narrowing/hydrocephalus risk and confirmation of faint post-contrast enhancement vs. blood vessel signal.
