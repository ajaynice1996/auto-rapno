# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00003  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
The following MRI sequences were supplied for evaluation:
- Pre-contrast T1-weighted (`T1n`)
- Post-contrast T1-weighted (`T1c`)
- T2-FLAIR (`T2f`)
- T2-weighted (`T2w`)

---

## 2. Findings
* **Lesion Location, Laterality, and Morphology:**  
  A well-circumscribed, mass-like intra-axial lesion centered within the cortical-subcortical region and adjacent white matter of the frontoparietal lobe is identified (most prominent on axial slices 84–110, coronal slices 125–146, sagittal slices 149–172).  
  *Note on laterality discrepancy:* The Stage 1 textual image interpretation describes the lesion in the right frontoparietal region, whereas the automated anatomical atlas segmentation registers the spatial overlap to left-sided structures (e.g., `ctx-lh-precentral` and `left cerebral white matter`). Human radiologist verification of image orientation and anatomical laterality is required.

* **Signal Characteristics:**  
  * **T1n (pre-contrast):** The lesion displays predominantly hypointense to slightly isointense signal relative to normal brain parenchyma.  
  * **T1c (post-contrast):** Demonstrates intense, near-complete, hyperintense contrast enhancement occupying the vast majority of the solid tumor volume.  
  * **T2f (FLAIR):** Displays prominent, relatively uniform T2/FLAIR hyperintensity within the main tumor mass, surrounded by a subtle, narrow perilesional rim of FLAIR hyperintensity.  
  * **T2w:** Intensely hyperintense signal throughout the mass with clear outer contours.

* **Internal Components:**  
  The lesion is predominantly solid and intensely enhancing. Automated segmentation measures an enhancing tumor (ET) volume of 13.734 mL. Non-enhancing tumor (NET) is measured as a small 1.038 mL region along the inferior-medial rim. No cystic component (CC) is present (0.0 mL).

* **Peritumoral Edema and Mass Effect:**  
  Peritumoral edema (ED) is minimal, measured by automated segmentation at 1.83 mL surrounding the anteromedial margin. Mild local sulcal effacement is observed, alongside minimal effacement/compression of the adjacent lateral ventricle body. No hydrocephalus, herniation, or significant midline shift is present.

---

## 3. Impression
1. Solitary, well-demarcated, intensely enhancing frontoparietal cortical-subcortical mass with minimal surrounding peritumoral edema and mild local mass effect.
2. Direct MRI signal characteristics show intense post-contrast enhancement and T2/FLAIR hyperintensity without macroscopic cystic breakdown.
3. Laterality discrepancy identified between text-based observations (right frontoparietal) and computational atlas output (left hemisphere precentral/postcentral region); manual verification is mandatory.
4. Provisional radiologic impression is suggestive of a primary neuroepithelial tumor / glioma spectrum, though definitive histopathological and molecular characterization is required.

---

## 4. Type
Frontoparietal enhancing intra-axial tumor (radiologic impression, not histopathologic diagnosis).

---

## 5. Characterization
* **Location:** Cortical-subcortical, frontoparietal region (involving precentral and postcentral gyral regions and subcortical white matter).
* **Circumscription:** Well-circumscribed, mass-like margins.
* **Solid/Cystic/Necrotic:** Predominantly solid with near-complete intense enhancement; non-enhancing solid components are minimal (1.038 mL); non-enhancing cystic cavity is absent (0.0 mL).
* **Signal Profile:** T1-hypointense/isointense, T2/FLAIR-hyperintense.
* **Enhancement Pattern:** Intense, solid, near-complete contrast enhancement.
* **Edema / Mass Effect:** Mild perilesional T2/FLAIR edema (1.83 mL); mild sulcal effacement and minimal adjacent ventricular compression without midline shift.

---

## 6. Grade
The radiological impression is suggestive of higher-grade tumor characteristics (provisional imaging-based estimate). This does not establish the definitive WHO CNS grade, which requires histopathological and molecular confirmation.

*Imaging rationale:* The presence of intense, near-complete post-contrast enhancement and solid mass-like architecture strongly suggests elevated microvascular permeability often seen in higher-grade neoplasms. However, the minimal extent of peritumoral edema and absence of macroscopic central necrosis are less typical, highlighting the necessity of formal tissue diagnosis.

---

## 7. Tumor segmentation and quantitative measurements

All measurements are derived from automated computational models aligned to the 1.0 mm³ isotropic T1 reference grid (shape: 240 × 240 × 155).

| Component | Label Values | Volume (mL) | Voxel Count | Volume (mm³) | Status / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ET** (Enhancing Tumor) | 1 | 13.734 | 13,734 | 13,734.0 | Present (red overlay) |
| **NET** (Non-Enhancing Tumor) | 2 | 1.038 | 1,038 | 1,038.0 | Present (lime overlay) |
| **CC** (Cystic Cavity) | 3 | 0.0 | 0 | 0.0 | Absent |
| **ED** (Peritumoral Edema) | 4 | 1.83 | 1,830 | 1,830.0 | Present (yellow overlay) |
| **TC** (Tumor Core) | 1, 2, 3 | 14.772 | 14,772 | 14,772.0 | Composite total (ET+NET+CC) |
| **WT** (Whole Tumor) | 1, 2, 3, 4 | 16.602 | 16,602 | 16,602.0 | Composite total (TC+ED) |

*Note: TC and WT represent composite model totals and must not be summed with component sub-labels.*

---

## 8. Anatomical distribution / spatial overlap

The automated atlas overlap results (nearest-neighbour alignment to T1 reference space) indicate spatial correspondence to the following anatomical regions. 

*Definitions:*
- `percent_tumor_in_anatomy`: Percentage of the specific tumor component volume located within the anatomical boundary.
- `percent_anatomy_occupied`: Percentage of the anatomical region volume occupied by the tumor component.

### Top Regional Overlaps by Component

* **Enhancing Tumor (ET, 13.734 mL):**
  - `ctx-lh-precentral`: 6.218 mL | 45.2745% of ET | 39.8079% of anatomy occupied
  - `left cerebral white matter`: 3.141 mL | 22.8702% of ET | 1.9153% of anatomy occupied
  - `CSF`: 1.851 mL | 13.4775% of ET | 1.1132% of anatomy occupied
  - `ctx-lh-postcentral`: 1.723 mL | 12.5455% of ET | 18.7568% of anatomy occupied
  - `ctx-lh-supramarginal`: 0.403 mL | 2.9343% of ET | 5.5236% of anatomy occupied

* **Non-Enhancing Tumor (NET, 1.038 mL):**
  - `left cerebral white matter`: 0.536 mL | 51.6378% of NET | 0.3268% of anatomy occupied
  - `ctx-lh-postcentral`: 0.246 mL | 23.6994% of NET | 2.678% of anatomy occupied
  - `ctx-lh-supramarginal`: 0.14 mL | 13.4875% of NET | 1.9189% of anatomy occupied
  - `ctx-lh-precentral`: 0.107 mL | 10.3083% of NET | 0.685% of anatomy occupied
  - `right cerebral white matter`: 0.005 mL | 0.4817% of NET | 0.0032% of anatomy occupied

* **Peritumoral Edema (ED, 1.83 mL):**
  - `left cerebral white matter`: 1.035 mL | 56.5574% of ED | 0.6311% of anatomy occupied
  - `ctx-lh-postcentral`: 0.517 mL | 28.2514% of ED | 5.6281% of anatomy occupied
  - `ctx-lh-precentral`: 0.186 mL | 10.1639% of ED | 1.1908% of anatomy occupied
  - `CSF`: 0.091 mL | 4.9727% of ED | 0.0547% of anatomy occupied
  - `ctx-lh-supramarginal`: 0.001 mL | 0.0546% of ED | 0.0137% of anatomy occupied

* **Tumor Core (TC, 14.772 mL):**
  - `ctx-lh-precentral`: 6.325 mL | 42.8175% of TC | 40.493% of anatomy occupied
  - `left cerebral white matter`: 3.677 mL | 24.8917% of TC | 2.2421% of anatomy occupied
  - `ctx-lh-postcentral`: 1.969 mL | 13.3293% of TC | 21.4348% of anatomy occupied
  - `CSF`: 1.852 mL | 12.5372% of TC | 1.1138% of anatomy occupied
  - `ctx-lh-supramarginal`: 0.543 mL | 3.6759% of TC | 7.4424% of anatomy occupied

* **Whole Tumor (WT, 16.602 mL):**
  - `ctx-lh-precentral`: 6.511 mL | 39.2182% of WT | 41.6837% of anatomy occupied
  - `left cerebral white matter`: 4.712 mL | 28.3821% of WT | 2.8732% of anatomy occupied
  - `ctx-lh-postcentral`: 2.486 mL | 14.9741% of WT | 27.0629% of anatomy occupied
  - `CSF`: 1.943 mL | 11.7034% of WT | 1.1686% of anatomy occupied
  - `ctx-lh-supramarginal`: 0.544 mL | 3.2767% of WT | 7.4561% of anatomy occupied

*Spatial overlap reflects computational intersection and does not establish histological tissue invasion or destruction.*

---

## 9. Image, segmentation, and anatomical QC
* **Validation and Grid QC:** The T1n reference grid, tumor mask, and automated SynthSeg anatomical segmentation share identical dimensions (240 × 240 × 155), voxel spacing (1.0 mm × 1.0 mm × 1.0 mm), and orientation matrix (`L`, `P`, `S`).
* **Regional SynthSeg QC Scores:** Not available from the supplied data (null).
* **Segmentation Mask Concordance:** ET (13.734 mL) and WT (16.602 mL) show strong spatial alignment with underlying T1c contrast enhancement and T2-FLAIR signal abnormalities. Small-volume NET (1.038 mL) and ED (1.83 mL) boundaries require manual inspection to ensure they are not artifacts of partial volume averaging.

---

## 10. Limitations and data discrepancies
1. **Demographics and Clinical History:** Patient age, sex, clinical presentation, and history are not provided.
2. **Laterality Discrepancy:** A direct contradiction exists between the Stage 1 text (which describes a right frontoparietal lesion) and the automated atlas quantification (which maps >99% of tumor overlap to left hemisphere structures, specifically `ctx-lh-precentral` and `left cerebral white matter`). Immediate human review of image orientation markers is required.
3. **Absence of Advanced Sequences:** Diffusion-weighted imaging (DWI/ADC), perfusion MRI (DSC/DCE), and MR spectroscopy were not provided; cellularity, vascularity, and metabolic profile cannot be quantitatively evaluated.
4. **Model-Derived Data:** Quantitative volumes and anatomical overlap percentages are model-generated estimations and do not replace histopathological assessment.

---

## 11. Summary
Intensely enhancing, well-demarcated frontoparietal intra-axial tumor displaying T2/FLAIR hyperintensity with minimal peritumoral edema and localized sulcal effacement. Quantitative tumor core volume is 14.772 mL, with near-complete contrast enhancement.

---

## 12. Review checklist
- [ ] **Laterality Verification:** Reconcile image orientation DICOM headers to determine whether the lesion is right-sided or left-sided (`ctx-lh-precentral`).
- [ ] **Small Component Validation:** Visually verify the NET (1.038 mL) and ED (1.83 mL) segmentation masks against T2f/T1c boundaries.
- [ ] **Anatomical / Functional Boundaries:** Precisely delineate involvement of the precentral gyrus (motor cortex) versus underlying subcortical white matter.
- [ ] **Mass Effect Evaluation:** Assess regional sulcal effacement and proximity to the lateral ventricle body.
- [ ] **Clinical and Histological Correlation:** Correlate imaging phenotype with neuropathological and molecular diagnostic findings.

---

## 13. Any other
* **Differential Diagnoses (for radiologist consideration):**
  - High-grade glioma (e.g., pediatric-type diffuse high-grade glioma).
  - Circumscribed low-grade glioma with intense enhancement (e.g., ganglioglioma, pilocytic astrocytoma, or pleomorphic xanthoastrocytoma).
* **Reference Report Comparison:** Not assessable; no radiologist reference report was supplied for this case.
* **Clinical / Pathology / Molecular Correlation:** Histopathological examination with molecular profiling (such as IDH status, histone gene alterations, or BRAF alterations) is required for definitive diagnostic classification.
