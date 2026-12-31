# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00048  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
- **Supplied MRI Sequences:**
  - T1-weighted native baseline (T1n)
  - T1-weighted post-contrast (T1c, including multiplanar axial, coronal, and sagittal displays)
  - T2-weighted (T2w)
  - T2-weighted Fluid-Attenuated Inversion Recovery (T2f / FLAIR)

---

## 2. Findings
- **Lesion Location and Laterality:**  
  The lesion is an intrinsic, deep-seated brainstem mass centered within the pons, demonstrating mild leftward asymmetric expansion. The centroid is located near the midline (offset: -4.22 mm to the left). Superiorly, signal abnormality extends toward the pontomesencephalic junction and left ventral diencephalon; inferiorly, it tracks toward the upper medulla; dorsolaterally, it extends into the left middle cerebellar peduncle.

- **Morphology and Margins:**  
  Large, bulbous, expansile mass with ill-defined, infiltrative margins. It expands the pontine parenchyma, encroaches upon the prepontine cistern anteriorly, and compresses the fourth ventricle floor dorsally.

- **Signal Characteristics:**  
  - **T1n:** Intrinsic signal is predominantly hypointense to isointense relative to adjacent brainstem and cerebellar tissue. No foci of pre-contrast hyperintensity are identified.  
  - **T1c:** Comparison of T1n with T1c demonstrates central and dorsal heterogeneous, patchy nodular contrast enhancement within the expanded pontine mass. Non-enhancing tumor components predominate in the peripheral margins. No circumferential or well-defined ring-like enhancement is present.  
  - **T2w / T2-FLAIR:** Diffuse, moderate-to-marked T2/FLAIR hyperintensity throughout the expanded pontine parenchyma, tracking into the pontomesencephalic junction, upper medulla, and left cerebellar white matter.

- **Hemorrhage Assessment:**  
  Comparison between T1n and T1c shows no evidence of intrinsic subacute T1 hyperintensity. In the absence of dedicated susceptibility-weighted imaging (SWI/T2*), microhemorrhage or subtle calcifications cannot be definitively excluded.

- **Cystic / Necrotic / Solid Components:**  
  The lesion is predominantly a solid, infiltrative pontine mass. Central non-enhancing regions on T1c correspond to non-enhancing infiltrative tumor components rather than discrete liquefactive necrotic cavities or well-formed cysts.

- **Peritumoral Edema:**  
  Minimal to absent surrounding vasogenic edema beyond the expanding mass boundary. High FLAIR signal predominantly represents direct non-enhancing tumor involvement.

- **Mass Effect and Ventricular System:**  
  Prominent local mass effect with expansion of the pons, obliteration of the prepontine cistern, and flattening/compression of the fourth ventricle. The cerebral aqueduct is partially narrowed. No overt supratentorial ventriculomegaly, acute obstructive hydrocephalus, or supratentorial midline shift is observed.

---

## 3. Impression
1. Large, expansile, infiltrative brainstem mass centered within the pons with minor leftward lateralization, extending into the pontomesencephalic junction, upper medulla, and left middle cerebellar peduncle.
2. Imaging characteristics demonstrate diffuse T2/FLAIR hyperintensity, heterogeneous central nodular post-contrast enhancement, and prominent local mass effect effacing the prepontine cistern and fourth ventricle, without significant surrounding vasogenic edema or liquefactive necrosis.
3. The radiological pattern strongly suggests an infiltrative brainstem neoplasm (such as a diffuse intrinsic pontine glioma / pediatric-type diffuse high-grade glioma spectrum). Definitive evaluation requires histopathologic, molecular, and clinical correlation.

---

## 4. Type
Infiltrative pontine / brainstem mass (radiologic impression, not histopathologic diagnosis).

---

## 5. Characterization
- **Location:** Deep-seated, brainstem-centered (predominantly pontine with leftward extension).
- **Circumscription:** Ill-defined, infiltrative margins.
- **Component Structure:** Solid-infiltrative pontine mass containing central patchy nodular enhancement without discrete liquefactive necrosis or cystic degeneration.
- **Signal Properties:** T1 hypointense/isointense, T2/FLAIR hyperintense.
- **Enhancement:** Heterogeneous central nodular enhancement on T1c.
- **Edema / Mass Effect:** Minimal true peritumoral edema; substantial regional mass effect with pontine expansion, effacement of the prepontine cistern, and compression of the fourth ventricle.

---

## 6. Grade
Radiological grade cannot be reliably estimated from the available imaging data.

*Note:* Although the mass displays heterogeneous nodular enhancement and infiltrative expansion, well-defined liquefactive necrosis and marked peritumoral vasogenic edema are not visible on the supplied MRI. Enhancement alone does not establish a high WHO grade.

---

## 7. Summary
Expansile intrinsic pontine mass with mild leftward asymmetry, showing diffuse T2/FLAIR hyperintensity, heterogeneous central nodular enhancement, and compression of the fourth ventricle. The findings are characteristic of an infiltrative brainstem neoplasm, requiring qualified clinical, histopathologic, and molecular correlation.

---

## 8. Any other
- **Differential Diagnosis:** Diffuse intrinsic pontine glioma (DIPG) / pediatric-type diffuse high-grade glioma; less likely a focal brainstem astrocytoma or ganglioglioma. Molecular alterations (e.g., H3 K27 status) represent hypotheses requiring formal tissue and molecular testing.
- **Reference Report Comparison:** Not assessable (no radiologist reference report supplied for this case).
- **Clinical & Imaging Caveats:** Correlate with clinical signs of cranial neuropathy, ataxia, or long-tract deficits; assess aqueductal patency for subtle upstream CSF obstruction; note absence of DWI/ADC and SWI/T2* sequences.

---

## 9. Tumor segmentation and quantitative measurements

| Component Label | Volume (mL) | Voxel Count | Volume (mm³) | Description |
| :--- | :--- | :--- | :--- | :--- |
| **ET** (Label 1) | 3.376 | 3,376 | 3,376.0 | Enhancing Tumor |
| **NET** (Label 2) | 16.404 | 16,404 | 16,404.0 | Non-Enhancing Tumor |
| **CC** (Label 3) | 0.001 | 1 | 1.0 | Cystic Component |
| **ED** (Label 4) | 0.005 | 5 | 5.0 | Peritumoral Edema |
| **TC** (Labels 1+2+3) | 19.781 | 19,781 | 19,781.0 | Tumor Core (Composite) |
| **WT** (Labels 1+2+3+4) | 19.786 | 19,786 | 19,786.0 | Whole Tumor (Composite) |

*Note:* Measurements are automated model outputs (nnU-Net segmentation pipeline) and do not represent independently confirmed histopathology. TC and WT are composite totals and are not additive to component labels.

---

## 10. Anatomical distribution / spatial overlap
- **Whole Tumor (WT, Total: 19.786 mL):**
  - **CSF:** 7.378 mL (37.29% of WT; occupies 4.55% of total CSF volume)
  - **Brain-stem:** 5.987 mL (30.26% of WT; occupies 50.18% of brainstem region)
  - **Left Cerebellum White Matter:** 1.852 mL (9.36% of WT; occupies 20.09% of region)
  - **Left Cerebellum Cortex:** 0.820 mL (4.14% of WT; occupies 1.77% of region)
  - **Left Ventral DC:** 0.761 mL (3.85% of WT; occupies 21.68% of region)

- **Enhancing Tumor (ET, Total: 3.376 mL):**
  - **Brain-stem:** 1.721 mL (50.98% of ET)
  - **CSF:** 0.916 mL (27.13% of ET)
  - **Left Cerebellum White Matter:** 0.588 mL (17.42% of ET)

- **Non-Enhancing Tumor (NET, Total: 16.404 mL):**
  - **CSF:** 6.460 mL (39.38% of NET)
  - **Brain-stem:** 4.265 mL (26.00% of NET)
  - **Left Cerebellum White Matter:** 1.263 mL (7.70% of NET)

*Interpretation Note:* Spatial overlap reflects computational correspondence on the reference grid; spatial overlap into CSF space is amplified by tumor mass effect and prepontine/4th ventricular displacement and does not imply direct parenchymal invasion.

---

## 11. Image, segmentation, and anatomical QC
- **Image Quality & Multiplanar Data:** Multi-sequence structural images (T1n, T1c, T2w, T2f) are clear and permit evaluation of brainstem mass effect. Multiplanar T1c reconstructions provide sagittal and coronal orientation.
- **Mask Concordance:** Segmentation overlays accurately match central nodular T1c enhancement (ET) and diffuse T2/FLAIR hyperintensity (NET).
- **Model Components:** Automated segmentation identified trace CC (0.001 mL) and minimal ED (0.005 mL).
- **SynthSeg Regional Quality Scores:** General white matter: 0.7725, General grey matter: 0.6559, General CSF: 0.5769, Cerebellum: 0.8332, Brainstem: 0.7512, Thalamus: 0.7547, Putamen+Pallidum: 0.7903, Hippocampus+Amygdala: 0.7521. (Regional QC scores describe anatomical segmentation reliability, not diagnostic confidence).

---

## 12. Limitations and data discrepancies
- **Clinical Data:** No demographic data, symptoms, duration, or previous clinical/pathological history were provided.
- **Sequences:** Absence of Diffusion-Weighted Imaging (DWI/ADC) to evaluate cellular restriction and Susceptibility-Weighted Imaging (SWI/T2*) to evaluate microhemorrhage/calcification.
- **Reference Data:** No radiologist-authored baseline report was supplied for direct comparative verification.

---

## 13. Review checklist
- [ ] Confirm rostral extent into the pontomesencephalic junction/diencephalon and caudal extent into the medulla.
- [ ] Verify leftward dorsolateral tracking into the left middle cerebellar peduncle.
- [ ] Evaluate aqueductal patency and temporal horns to rule out early non-communicating hydrocephalus.
- [ ] Confirm central patchy nodular T1c enhancement versus surrounding non-enhancing tumor core.
- [ ] Verify absence of true liquefactive necrosis or marked vasogenic edema.