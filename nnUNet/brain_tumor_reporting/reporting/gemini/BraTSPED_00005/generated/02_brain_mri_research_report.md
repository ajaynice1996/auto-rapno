# Brain MRI Report — Research Draft

**Subject/Case ID:** BraTSPED_00005  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data

- **MRI Sequences Available:** 
  - T1-weighted native (T1n): Axial, Coronal, Sagittal, and Multiplanar 3×3 collages.
  - T1-weighted post-contrast (T1c): Axial, Coronal, Sagittal, and Multiplanar 3×3 collages.
  - T2-weighted (T2w): Axial, Coronal, Sagittal, and Multiplanar 3×3 collages.
  - T2-weighted FLAIR (T2f): Axial, Coronal, Sagittal, and Multiplanar 3×3 collages.
  - Matched cross-sequence axial comparison panel (`v3`).
- **Computational Outputs:**
  - Automated tumor segmentation masks and overlays (ET, NET, CC, WT).
  - Quantitative component volume and anatomical overlap CSV/JSON files.
  - SynthSeg anatomical segmentation output and spatial validation report.
- **Demographics / Acquisition Details:** 
  - Patient age: Not provided.
  - Patient sex: Not provided.
  - Clinical history: Not provided.

---

## 2. Findings

### Primary Lesion Morphology and Location
- **Location:** Deep midline mass centered within the third ventricle and pineal/tectal region.
- **Morphology & Margins:** The mass exhibits relatively well-defined outer contours with heterogeneous internal architecture.
- **Signal Characteristics:**
  - **T1n:** Heterogeneous iso- to hypointense signal relative to normal deep gray matter structures.
  - **T1c:** Marked, heterogeneous T1 hyperintensity (enhancement) throughout the solid portions of the mass, with central and peripheral non-bright focal areas corresponding to internal fluid/cystic or necrotic pockets.
  - **T2w / T2f:** Predominantly T2/FLAIR hyperintense with internal structural heterogeneity.

### Surrounding Brain Parenchyma and Edema
- **Peritumoral Edema:** No extensive parenchymal vasogenic edema is present within adjacent brain tissue (peritumoral edema segmentation volume = 0.0 mL).
- **Periventricular Abnormality:** High T2-FLAIR signal intensity lines the ependymal margins of the expanded lateral ventricles, consistent with transependymal CSF resorption/edema secondary to acute/subacute outflow obstruction.

### Mass Effect and Ventricular System
- **Mass Effect:** Direct expansion of the third ventricle with severe lateral displacement and compression of the bilateral thalami, as well as inferior displacement/compression of the tectal plate and dorsal midbrain.
- **Ventricular System & Hydrocephalus:** Effacement of the cerebral aqueduct of Sylvius resulting in severe obstructive hydrocephalus, demonstrated by marked bilateral supratentorial ventriculomegaly involving the frontal, temporal, and atrium/occipital horns.

---

## 3. Impression

1. **Midline Solid-Cystic Mass:** Centered within the third ventricle and pineal/tectal region, demonstrating heterogeneous signal and marked contrast enhancement.
2. **Severe Obstructive Hydrocephalus:** Marked bilateral supratentorial ventriculomegaly with transependymal CSF resorption/edema resulting from mechanical compression/effacement of the third ventricle and cerebral aqueduct.
3. **Regional Mass Effect:** Significant compression and lateral displacement of the bilateral thalami and dorsal midbrain (tectal plate).

---

## 4. Type

**Provisional radiologic lesion category:** Midline third ventricular / pineal-tectal region solid-cystic mass (*radiologic impression, not histopathologic diagnosis*).

---

## 5. Characterization

- **Location:** Deep midline, third ventricle / pineal-tectal region.
- **Circumscription:** Well-defined outer contours with internal structural complexity.
- **Lesion Composition:** Heterogeneous solid-cystic appearance with central and peripheral non-enhancing fluid pockets.
- **Signal Phenotype:** Iso- to hypointense on T1n; hyperintense on T2w/T2f; marked heterogeneous T1 enhancement on T1c.
- **Edema / Mass Effect:** Lack of peritumoral vasogenic parenchyma edema (ED = 0.0 mL); significant periventricular transependymal edema; marked local mass effect causing aqueductal effacement and severe obstructive hydrocephalus.

---

## 6. Grade

Radiological grade cannot be reliably estimated from the available imaging data.

*The radiological impression is suggestive of indeterminate tumor characteristics based on imaging alone. This does not establish the definitive WHO CNS grade, which requires histopathological and molecular confirmation.*

---

## 7. Summary

Midline solid-cystic mass centered within the third ventricle and pineal-tectal region displaying marked heterogeneous contrast enhancement and severe regional mass effect. The lesion causes effacement of the cerebral aqueduct leading to severe secondary obstructive hydrocephalus with marked supratentorial ventriculomegaly and transependymal edema. Urgent neurosurgical and radiological evaluation is indicated.

---

## 8. Any other

- **Differential Diagnosis (Possibilities for radiologist consideration):**
  - Pineal region neoplasms (e.g., pineoblastoma, pineocytoma).
  - Germ cell tumors (e.g., germinoma, non-seminomatous germ cell tumor).
  - Midline glioma (e.g., tectal/thalamic glioma).
  - Ependymoma.
- **Reference Report Comparison:** Not assessable (no reference radiologist report supplied).
- **Correlation Requested:** Formal clinical, histopathological, and molecular diagnostic correlation is required for definitive characterization.

---

## 9. Tumor segmentation and quantitative measurements

*All measurements below are automated model-derived values aligned to the 1.0 mm³ T1n reference grid.*

| Component Label | Description | Voxel Count | Volume (mm³) | Volume (mL) |
| :--- | :--- | :--- | :--- | :--- |
| **ET** (Label 1) | Enhancing Tumor | 12,095 | 12,095.0 | 12.095 |
| **NET** (Label 2) | Non-Enhancing Tumor | 1,327 | 1,327.0 | 1.327 |
| **CC** (Label 3) | Cystic Component | 3,817 | 3,817.0 | 3.817 |
| **ED** (Label 4) | Peritumoral Edema | 0 | 0.0 | 0.000 |
| **TC** (Labels 1+2+3) | Tumor Core (Composite) | 17,239 | 17,239.0 | 17.239 |
| **WT** (Labels 1+2+3+4) | Whole Tumor (Composite) | 17,239 | 17,239.0 | 17.239 |

*Note: Peritumoral edema (ED, Label 4) measured volume is 0.0 mL. TC and WT are derived composite totals and must not be added to their component labels.*

---

## 10. Anatomical distribution / spatial overlap

*Spatial overlap represents voxel-wise spatial alignment on standard atlas grids and does not constitute evidence of tissue invasion, infiltration, or tumor origin.*

### Top Anatomical Overlaps by Component

- **Enhancing Tumor (ET, Total: 12.095 mL):**
  - **CSF (Label 24):** 2.687 mL overlap — 22.22% of ET volume, occupying 1.17% of total CSF space.
  - **Right cerebral white matter (Label 41):** 2.058 mL overlap — 17.02% of ET volume, occupying 0.67% of right cerebral white matter.
  - **Left thalamus (Label 10):** 1.907 mL overlap — 15.77% of ET volume, occupying 19.56% of left thalamus volume.
  - **Right thalamus (Label 49):** 0.970 mL overlap — 8.02% of ET volume, occupying 39.95% of right thalamus volume.
  - **Left ventral DC (Label 28):** 0.965 mL overlap — 7.98% of ET volume, occupying 30.48% of left ventral DC volume.

- **Cystic Component (CC, Total: 3.817 mL):**
  - **Left ventral DC (Label 28):** 0.985 mL overlap — 25.81% of CC volume, occupying 31.11% of left ventral DC volume.
  - **CSF (Label 24):** 0.907 mL overlap — 23.76% of CC volume, occupying 0.40% of total CSF space.
  - **Left thalamus (Label 10):** 0.459 mL overlap — 12.03% of CC volume, occupying 4.71% of left thalamus volume.
  - **Right cerebral white matter (Label 41):** 0.450 mL overlap — 11.79% of CC volume, occupying 0.15% of right cerebral white matter.

- **Non-Enhancing Tumor (NET, Total: 1.327 mL):**
  - **CSF (Label 24):** 0.365 mL overlap — 27.51% of NET volume, occupying 0.16% of total CSF space.
  - **Brain-stem (Label 16):** 0.101 mL overlap — 7.61% of NET volume, occupying 0.63% of brainstem volume.

- **Whole Tumor (WT / TC, Total: 17.239 mL):**
  - **CSF (Label 24):** 3.959 mL overlap — 22.97% of WT volume, occupying 1.73% of total CSF space.
  - **Right cerebral white matter (Label 41):** 2.509 mL overlap — 14.55% of WT volume, occupying 0.82% of right cerebral white matter.
  - **Left thalamus (Label 10):** 2.366 mL overlap — 13.72% of WT volume, occupying 24.26% of left thalamus volume.
  - **Left ventral DC (Label 28):** 1.965 mL overlap — 11.40% of WT volume, occupying 62.07% of left ventral DC volume.
  - **Right thalamus (Label 49):** 1.014 mL overlap — 5.88% of WT volume, occupying 41.76% of right thalamus volume.

---

## 11. Image, segmentation, and anatomical QC

- **Grid and Registration Validation:** Validation report confirms spatial alignment between original T1 images, tumor mask, and SynthSeg outputs (Shape: 240×240×155, Voxel spacing: 1.0×1.0×1.0 mm³, Orientation: L-P-S, Affine matrices matched).
- **SynthSeg Regional QC:** Not supplied in technical summary.
- **Image Quality Observations:** Mild anisotropy and step-artifacts visible on coronal and sagittal reformats due to slice thickness.
- **Model Predictions:** Small sub-components (such as NET at 1.327 mL) require visual confirmation as automated tools can produce boundary artifacts along fluid-tissue interfaces.

---

## 12. Limitations and data discrepancies

- **Missing Clinical Data:** Patient age, sex, clinical presentation, laboratory findings, and previous studies are unavailable.
- **Histopathology / Molecular Subtype:** No tissue diagnosis or molecular marker status provided.
- **Image Data Limitations:** Advanced functional sequences (diffusion-weighted imaging/ADC, perfusion imaging, spectroscopy) were not provided.
- **Model Overlap Limitations:** Automated spatial overlap metrics are distorted by severe ventricular dilation and mass effect, and do not establish direct anatomical tissue destruction or infiltration.

---

## 13. Review checklist

- [ ] Confirm degree of severe obstructive hydrocephalus and evaluate urgent clinical/neurosurgical intervention criteria.
- [ ] Verify mass effect on the tectal plate, midbrain, and cerebral aqueduct.
- [ ] Confirm spatial boundaries of the ET (12.095 mL), CC (3.817 mL), and NET (1.327 mL) segmentation labels relative to T1c and T2/FLAIR images.
- [ ] Validate distinction between periventricular transependymal CSF edema and potential parenchymal edema.
- [ ] Correlate radiological findings with clinical history and urgent neurosurgical consultation.