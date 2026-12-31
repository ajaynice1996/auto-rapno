# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following input images for subject **BraTSPED_00176** were reviewed:

* **Original MRI without overlays**:
  * `BraTSPED_00176_matched_axial_comparison_v3.png`: 4-sequence axial collage (Row 1: T1n, Row 2: T1c, Row 3: T2f, Row 4: T2w).
  * `BraTSPED_00176_T1n_axial_collage.png`: T1-weighted native non-contrast axial series.
  * `BraTSPED_00176_T1c_axial_collage.png`: T1-weighted post-contrast axial series.
  * `BraTSPED_00176_T2f_axial_collage.png`: T2-FLAIR axial series.
  * `BraTSPED_00176_T1c_multiplanar_3x3.png`: T1-weighted post-contrast multiplanar series (axial, coronal, sagittal).
* **Segmentation overlays & anatomical visualizations**:
  * `BraTSPED_00176_combined_tumor_anatomy.png`: Combined figure with multiplanar T1n, model-predicted segmentation overlays, component volume table, and top anatomical region overlap table.
  * `BraTSPED_00176_WT_T1c_axial_overlay.png`: Whole tumor (WT) segmentation overlay on T1c axial series.
  * `BraTSPED_00176_ET_T1c_axial_overlay.png`: Enhancing tumor (ET) segmentation overlay on T1c axial series.
  * `BraTSPED_00176_NET_T2f_axial_overlay.png`: Non-enhancing tumor (NET) segmentation overlay on T2f axial series.
  * `BraTSPED_00176_ED_T1c_axial_overlay.png`: Peritumoral edema (ED) segmentation overlay on T1c axial series.

*Note*: Image 17 and dedicated susceptibility-weighted imaging (SWI/T2*) are not supplied in this dataset batch.

---

## 2. Original MRI observations by sequence

* **T1n (Native T1-weighted)**:
  * Observed on `BraTSPED_00176_T1n_axial_collage.png` and `BraTSPED_00176_matched_axial_comparison_v3.png`.
  * Demonstrates a large, expansile, predominantly hypointense to subtle T1-isointense mass centered in the right fronto-temporal lobe, insula, and adjacent right deep cerebral white matter.
  * Cortical gyral expansion and sulcal effacement are visible along the right temporal and insular regions.
  * No hyperintense T1 focus suspicious for acute macroscopic blood products or dense lipid accumulation is identified.

* **T1c (Post-contrast T1-weighted)**:
  * Observed on `BraTSPED_00176_T1c_axial_collage.png` and `BraTSPED_00176_T1c_multiplanar_3x3.png`.
  * The large mass is overwhelmingly non-enhancing relative to background parenchyma.
  * A very small, focal, nodular area of subtle contrast enhancement is present in the anterior right temporal lobe / cortex region.
  * Multiplanar T1c views show severe compression of the right lateral ventricle and mass effect extending across the deep hemispheric white matter.

* **T2w (T2-weighted)**:
  * Observed on `BraTSPED_00176_matched_axial_comparison_v3.png` (Row 4).
  * The mass exhibits broad, heterogeneous, predominantly hyperintense T2 signal throughout the expanding right temporal lobe, insula, and deep subcortical white matter.
  * Sharp anatomical displacement of the basal ganglia and internal capsule structures is noted.

* **T2f (T2-FLAIR)**:
  * Observed on `BraTSPED_00176_T2f_axial_collage.png` and `BraTSPED_00176_matched_axial_comparison_v3.png` (Row 3).
  * Prominent, widespread T2-FLAIR hyperintensity involves the right temporal cortex, subcortical white matter, insular cortex, and extends superiorly/posteriorly into the right parietal white matter and deep hemispheric white matter.
  * Surrounding finger-like FLAIR hyperintensity extending into the posterior parietal/corona radiata white matter represents peritumoral edema.

---

## 3. Lesion location, morphology, and apparent extent

* **Location & Laterality**:
  * Epicenter is located in the **right hemisphere**, involving the right temporal lobe, insula, right frontal operculum, and extending into the deep right cerebral white matter and thalamocapsular region (`BraTSPED_00176_T1c_multiplanar_3x3.png`, `BraTSPED_00176_combined_tumor_anatomy.png`).
  * Centroid offset is reported as 36.05 mm to the right of midline, confirmed on original MRI panels where the mass is centered on the patient's right side (viewer's left per burned-in **R** marker).
* **Morphology & Extent**:
  * Large, infiltrative and expansile mass causing significant enlargement of the right temporal lobe and gyral widening of the insula and frontal operculum.
  * Extends deep into the right hemispheric white matter and right capsuloganglionic region.
  * Posterior and superior margin extends toward the parietal white matter.

---

## 4. Signal and enhancement characteristics

* **Signal**: T1-hypointense, T2-hyperintense, and T2-FLAIR hyperintense throughout the expanded right temporal and insular parenchymal components.
* **Enhancement**: 
  * **Present** (focal, minimal).
  * Predominantly non-enhancing expansile mass with only a tiny, focal nodular enhancement focus in the right temporal region (`BraTSPED_00176_ET_T1c_axial_overlay.png`, `BraTSPED_00176_T1c_axial_collage.png`).
  * Measured ET volume is 3.470 mL within a whole tumor volume of 241.707 mL.

---

## 5. Cystic/necrotic/solid components

* **Cyst or necrosis**: **Absent**.
  * No central fluid-CSF-like necrotic core or discrete cystic cavity is seen on T1n, T1c, or T2/FLAIR images (`BraTSPED_00176_combined_tumor_anatomy.png`).
  * Measured CC volume is 0.000 mL.
  * The lesion is expansile and solid/infiltrative in appearance.

---

## 6. Edema and mass effect

* **Edema**: **Present**.
  * T2/FLAIR hyperintensity extending beyond the expansile tumor margin into the deep right parietal and subcortical white matter with finger-like extension and relative cortical sparing (`BraTSPED_00176_ED_T1c_axial_overlay.png`). Measured ED volume is 35.346 mL.
* **Mass Effect**: **Present**.
  * Severe compression and near-total effacement of the right temporal horn and right lateral ventricle body (`BraTSPED_00176_T1c_axial_collage.png`, `BraTSPED_00176_T2f_axial_collage.png`).
  * Effacement of adjacent temporal, insular, and frontoparietal cortical sulci.
  * Medial displacement of the right basal ganglia, thalamus, and third ventricle.
* **Hydrocephalus**: **Absent**.
  * The compressed right lateral ventricle and third ventricle do not cause upstream ventricular enlargement, ballooning of temporal horns, or transependymal CSF seepage. The contralateral left lateral ventricle remains non-dilated.
* **Hemorrhage**: Macroscopic blood products are **absent on T1n–T1c** comparison (no intrinsic T1 hyperintensity identified on native T1n). Microhemorrhage is not assessable due to missing SWI/T2* sequences.

---

## 7. Midline shift effect

* **Midline shift**: **Present**.
  * Prominent leftward displacement of midline structures, including the septum pellucidum and third ventricle, secondary to mass effect from the expansile right fronto-temporo-insular mass (`BraTSPED_00176_T1c_multiplanar_3x3.png`, `BraTSPED_00176_T1n_axial_collage.png`).

---

## 8. Segmentation overlay observations

* **ET (Enhancement Overlay)**: Confines to a tiny nodular region of focal enhancement in the anterior right temporal lobe (`BraTSPED_00176_ET_T1c_axial_overlay.png`, 3.470 mL).
* **NET (Non-Enhancing Tumor Overlay)**: Covers the large expansile non-enhancing solid core throughout the right temporal lobe, insula, and deep subcortical white matter (`BraTSPED_00176_NET_T2f_axial_overlay.png`, 202.891 mL).
* **ED (Edema Overlay)**: Captures the hyperintense white matter signal extending superiorly and posteriorly into the deep right cerebral white matter (`BraTSPED_00176_ED_T1c_axial_overlay.png`, 35.346 mL).
* **CC (Cystic Component Overlay)**: 0.000 mL (absent).

---

## 9. Anatomical visualization observations

* Top SynthSeg atlas overlap regions from `BraTSPED_00176_combined_tumor_anatomy.png`:
  1. Right cerebral white matter: 93.478 mL (38.67% of tumor)
  2. Superior temporal gyrus (`ctx-rh-superiortemporal`): 20.991 mL (8.68% of tumor)
  3. Middle temporal gyrus (`ctx-rh-middletemporal`): 13.917 mL (5.76% of tumor)
  4. Insula (`ctx-rh-insula`): 11.786 mL (4.88% of tumor)
  5. CSF: 11.593 mL (4.80% of tumor)
* Anatomical overlap represents spatial alignment context and does not establish histological invasion or tissue origin.

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Synthesis**:
  * Large, expansile, non-enhancing/subtly enhancing T1-hypointense and T2/FLAIR-hyperintense mass centered in the right temporal lobe, insula, and deep right hemispheric white matter.
  * Causes prominent mass effect, sulcal effacement, right lateral ventricular compression, and leftward midline shift.
  * Peritumoral edema extends into the right hemispheric white matter.
  * No evidence of necrosis, cystic degeneration, macroscopic hemorrhage, or hydrocephalus.
* **Provisional Radiologic Pattern**:
  * Infiltrative hemispheric glioma pattern / diffuse low-grade glioma pattern (radiologic impression, not histopathologic or molecular diagnosis).
  * Given the combination of large tumor volume, broad expansile involvement, predominant non-enhancement, and lack of central necrosis, a low-grade diffuse neuroepithelial lesion / diffuse glioma pattern is favored visually, though high-grade neuroepithelial entities remain a differential consideration.

---

## 11. Image quality, uncertainty, and limitations

* Image quality across axial multi-sequence collages is satisfactory for structural evaluation.
* Diffusion-weighted imaging (DWI), susceptibility-weighted imaging (SWI/T2*), MRS, and perfusion imaging were not supplied.
* Microhemorrhage and cellularity/diffusion restriction cannot be evaluated without SWI and DWI.
* Grade and definitive histopathological or molecular subtype cannot be determined from MRI alone.

---

## 12. Items requiring radiologist verification

1. Confirmation of subtle focal temporal enhancement vs non-enhancing tumor boundaries.
2. Degree of midline shift and mass effect on adjacent basal ganglia and brainstem structures.
3. Extent of peritumoral edema versus non-enhancing infiltrative tumor margin in the deep right cerebral white matter.
4. Evaluation for microhemorrhage or restricted diffusion upon clinical review of full DICOM/SWI/DWI datasets.