# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00002  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
- **Supplied MRI Sequences**: Pre-contrast T1-weighted ($\text{T1n}$), post-contrast T1-weighted ($\text{T1c}$), T2-weighted ($\text{T2w}$), and T2-FLAIR ($\text{T2f}$).

---

## 2. Findings
- **Lesion Location and Laterality**: There is a left-sided, deep-seated, expansile mass centered within the left thalamus.
- **Morphology and Margins**: The mass is rounded and well-circumscribed with smooth outer margins. Inferiorly, it extends toward the left ventral diencephalon and upper brainstem interface. Superiorly and medially, it abuts the third ventricle and the floor of the left lateral ventricle.
- **Sequence-Specific Signal**:
  - **$\text{T1n}$ (Pre-contrast)**: Predominantly hypointense to isointense relative to adjacent deep gray matter, with a uniform hypointense core.
  - **$\text{T1c}$ (Post-contrast)**: Demonstrates an internal central zone of heterogeneous signal intensity with subtle, focal internal contrast enhancement.
  - **$\text{T2w}$**: Prominent, homogeneous hyperintensity with sharply demarcated outer boundaries.
  - **$\text{T2f}$ (T2-FLAIR)**: Uniformly hyperintense signal throughout the lesion body.
- **Peritumoral Edema**: No significant surrounding hyperintense vasogenic edema is observed in the adjacent cerebral white matter on T2-FLAIR images.
- **Mass Effect and Ventricular Hydrodynamics**: Moderate local mass effect is present, causing medial displacement and effacement/narrowing of the third ventricle toward the right side. The frontal horn and body of the left lateral ventricle demonstrate mild superior and lateral displacement/compression.
- **Other Modalities**: Diffusion-weighted imaging ($\text{DWI/ADC}$) and susceptibility-weighted imaging ($\text{SWI/T2*}$) are not available from the supplied data.

---

## 3. Impression
1. Expansile, well-circumscribed, T2/FLAIR-hyperintense deep-seated mass centered within the left thalamus, extending into the left ventral diencephalon and upper brainstem interface.
2. Predominantly non-enhancing core with subtle focal internal contrast enhancement on $\text{T1c}$ and near-complete absence of surrounding peritumoral FLAIR hyperintensity.
3. Local mass effect resulting in third ventricle effacement and mild compression of the left lateral ventricle. Differential considerations include pediatric low-grade glioma (e.g., pilocytic astrocytoma, ganglioglioma) versus diffuse midline glioma spectrum; definitive diagnosis requires histopathological and molecular correlation.

---

## 4. Type
Thalamic / deep-seated gliomatous mass (radiologic impression, not histopathologic diagnosis).

---

## 5. Characterization
- **Location**: Deep-seated, centered in the left thalamus with extension into the left ventral diencephalon and upper brainstem interface.
- **Circumscription**: Well-circumscribed and sharply marginated on T2/FLAIR.
- **Solid/Cystic/Necrotic**: Predominantly solid appearance; automated cystic component ($\text{CC}$) volume is $0.0\text{ mL}$.
- **Signal & Enhancement**: T1 hypointense/isointense, T2/FLAIR homogeneously hyperintense, with subtle internal focal contrast enhancement on post-contrast $\text{T1c}$.
- **Edema & Mass Effect**: Minimal/absent peritumoral edema; moderate local mass effect compressing the third ventricle.

---

## 6. Grade
The radiological impression is suggestive of lower-grade tumor characteristics (provisional imaging-based estimate). This does not establish the definitive WHO CNS grade, which requires histopathological and molecular confirmation.

*Supporting Rationale*: The mass exhibits well-demarcated margins on T2/FLAIR, predominantly non-enhancing T1 signal with only subtle focal internal enhancement, and a lack of significant surrounding vasogenic edema or invasive parenchymal destruction. However, its deep thalamic location requires cautious clinical evaluation.

---

## 7. Tumor segmentation and quantitative measurements

| Subregion / Composite | Label Value(s) | Volume ($\text{mL}$) | Voxel Count | Status / Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Enhancing Tumor ($\text{ET}$)** | 1 | 3.316 | 3,316 | Present (internal focal region) |
| **Non-Enhancing Tumor ($\text{NET}$)** | 2 | 14.164 | 14,164 | Present (predominant component) |
| **Cystic Component ($\text{CC}$)** | 3 | 0.0 | 0 | Absent |
| **Peritumoral Edema ($\text{ED}$)** | 4 | 0.017 | 17 | Present (trace/edge voxels) |
| **Tumor Core ($\text{TC}$)** | 1, 2, 3 | 17.48 | 17,480 | Composite total ($\text{ET} + \text{NET} + \text{CC}$) |
| **Whole Tumor ($\text{WT}$)** | 1, 2, 3, 4 | 17.497 | 17,497 | Composite total ($\text{TC} + \text{ED}$) |

*Note: All quantitative volumes and voxel counts are model-derived automated segmentation outputs aligned to the 1.0 mm³ isotropic T1n reference grid.*

---

## 8. Anatomical distribution / spatial overlap
Automated voxel-wise anatomical overlap analysis demonstrates the following spatial relationships:
- **Left Thalamus**: Whole tumor ($\text{WT}$) overlap is $11.567\text{ mL}$, occupying $95.8088\%$ of the left thalamus structure and representing $66.1085\%$ of the total tumor volume ($\text{percent\_tumor\_in\_anatomy}$). Non-enhancing tumor ($\text{NET}$) overlaps $8.299\text{ mL}$ ($68.7402\%$ of anatomy occupied; $58.5922\%$ of $\text{NET}$). Enhancing tumor ($\text{ET}$) overlaps $3.265\text{ mL}$ ($27.0438\%$ of anatomy occupied; $98.462\%$ of $\text{ET}$).
- **Left Ventral Diencephalon**: $\text{WT}$ overlap is $1.694\text{ mL}$, occupying $35.867\%$ of the left ventral diencephalon and representing $9.6817\%$ of the total tumor volume.
- **Brainstem**: $\text{WT}$ overlap is $0.962\text{ mL}$, occupying $5.554\%$ of the brainstem and representing $5.4981\%$ of the total tumor volume.
- **Left Cerebral White Matter**: $\text{WT}$ overlap is $2.488\text{ mL}$, occupying $1.5445\%$ of left cerebral white matter and representing $14.2196\%$ of the total tumor volume.
- **Third Ventricle**: $\text{WT}$ spatial overlap is $0.345\text{ mL}$, occupying/effacing $21.3755\%$ of the third ventricle cavity and representing $1.9718\%$ of the total tumor volume.

*Caution: Spatial overlaps represent computational co-localization after linear/nearest-neighbor grid alignment and do not establish histological invasion or tissue destruction.*

---

## 9. Image, segmentation, and anatomical QC
- **Image Quality & Alignment**: High structural contrast across $\text{T1n}$, $\text{T1c}$, $\text{T2w}$, and $\text{T2f}$. Spatial grid alignment confirmed (240 × 240 × 155, 1.0 mm isotropic spacing).
- **SynthSeg Regional QC Scores**:
  - General White Matter: 0.7837
  - General Grey Matter: 0.6801
  - General CSF: 0.9062
  - Cerebellum: 0.8841
  - Brainstem: 0.8672
  - Thalamus: 0.8725
  - Putamen + Pallidum: 0.8575
  - Hippocampus + Amygdala: 0.7804
  *(Note: QC scores evaluate anatomical segmentation registration and label quality, not diagnostic confidence or tumor presence).*
- **Mask Concordance**: $\text{WT}$ and $\text{NET}$ boundaries show strong visual concordance with T2/FLAIR hyperintensity. $\text{ET}$ matches the central internal signal variation on $\text{T1c}$. The 17-voxel ($0.017\text{ mL}$) $\text{ED}$ mask represents isolated edge pixels rather than true parenchymal edema.

---

## 10. Limitations and data discrepancies
1. **Missing Clinical/Pathology Data**: Patient age, sex, clinical history, signs/symptoms, and histopathology are not available.
2. **Missing Sequences**: Absence of SWI/T2* and DWI/ADC limits the evaluation of microhemorrhage, calcification, and restricted diffusion.
3. **ED Discrepancy**: The automated $\text{ED}$ label detects $0.017\text{ mL}$ (17 voxels), which is visually negligible and likely reflects automated rim partial-volume noise rather than clinical vasogenic edema.
4. **Anatomical Displacement**: Deformed brain anatomy and third ventricle effacement may cause local automated SynthSeg boundary inaccuracies.

---

## 11. Summary
Expansile, well-circumscribed T2/FLAIR-hyperintense mass centered within the left thalamus and left ventral diencephalon with subtle focal internal contrast enhancement, negligible peritumoral edema, and moderate mass effect upon the third ventricle.

---

## 12. Review checklist
- [ ] Confirm whether internal central T1c heterogeneity represents true focal contrast enhancement or intrinsic T1 signal alteration.
- [ ] Verify the absence of peritumoral vasogenic edema (confirming the 17-voxel $\text{ED}$ label as computational edge noise).
- [ ] Assess the degree of third ventricle effacement and evaluate aqueductal patency for subclinical cerebrospinal fluid obstruction.
- [ ] Confirm the inferior margin of the lesion relative to the left ventral diencephalon and upper brainstem junction.

---

## 13. Any other
- **Differential Diagnosis**: Pediatric low-grade glioma (e.g., pilocytic astrocytoma, low-grade astrocytoma) vs. diffuse midline glioma spectrum (H3 K27-altered hypothesis requiring molecular verification).
- **Reference-Report Comparison**: Not assessable (no radiologist reference report supplied).
- **Clinical/Molecular Correlation**: Histopathological correlation and molecular profiling (e.g., BRAF, IDH, and H3 status) are required for definitive classification.
- **Caveats**: Absence of DWI/SWI limits assessment of microhemorrhage, calcification, or tissue cellularity.
