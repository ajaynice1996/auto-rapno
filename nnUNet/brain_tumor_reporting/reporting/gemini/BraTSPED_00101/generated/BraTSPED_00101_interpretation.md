# 02 — Brain MRI Image Interpretation (Stage 1)

**Subject ID:** BraTSPED_00101 
**Stage:** Stage 1 — Image Interpretation (Research Draft)

---

### 1. Image Inventory and Evidence Reviewed

The following 25 image files supplied for case `BraTSPED_00101` were reviewed:

* **Original MRI (Unsegmented):**
  * `BraTSPED_00101_T1n_axial_collage.png` (Axial T1n native non-contrast)
  * `BraTSPED_00101_T1n_coronal_collage.png` (Coronal T1n native non-contrast)
  * `BraTSPED_00101_T1n_sagittal_collage.png` (Sagittal T1n native non-contrast)
  * `BraTSPED_00101_T1n_multiplanar_3x3.png` (Multiplanar T1n native 3x3)
  * `BraTSPED_00101_T1c_axial_collage.png` (Axial T1c post-contrast)
  * `BraTSPED_00101_T1c_coronal_collage.png` (Coronal T1c post-contrast)
  * `BraTSPED_00101_T1c_sagittal_collage.png` (Sagittal T1c post-contrast)
  * `BraTSPED_00101_T1c_multiplanar_3x3.png` (Multiplanar T1c post-contrast 3x3)
  * `BraTSPED_00101_T2f_axial_collage.png` (Axial T2-FLAIR)
  * `BraTSPED_00101_T2f_coronal_collage.png` (Coronal T2-FLAIR)
  * `BraTSPED_00101_T2f_sagittal_collage.png` (Sagittal T2-FLAIR)
  * `BraTSPED_00101_T2f_multiplanar_3x3.png` (Multiplanar T2-FLAIR 3x3)
  * `BraTSPED_00101_T2w_axial_collage.png` (Axial T2-weighted)
  * `BraTSPED_00101_T2w_coronal_collage.png` (Coronal T2-weighted)
  * `BraTSPED_00101_T2w_sagittal_collage.png` (Sagittal T2-weighted)
  * `BraTSPED_00101_T2w_multiplanar_3x3.png` (Multiplanar T2-weighted 3x3)
  * `BraTSPED_00101_matched_axial_comparison_v3.png` (Matched axial slice comparison across T1n, T1c, T2f, T2w)

* **Segmentation Overlays (Model-Derived):**
  * `BraTSPED_00101_ET_T1n_axial_overlay.png`, `BraTSPED_00101_ET_T1c_axial_overlay.png`, `BraTSPED_00101_ET_T2f_axial_overlay.png`, `BraTSPED_00101_ET_T2w_axial_overlay.png`, `BraTSPED_00101_ET_T1c_multiplanar_3x3_overlay.png` (Enhancing Tumor mask)
  * `BraTSPED_00101_NET_T1n_axial_overlay.png`, `BraTSPED_00101_NET_T1c_axial_overlay.png`, `BraTSPED_00101_NET_T2f_axial_overlay.png`, `BraTSPED_00101_NET_T2w_axial_overlay.png`, `BraTSPED_00101_NET_T1c_multiplanar_3x3_overlay.png` (Non-Enhancing Tumor mask)
  * `BraTSPED_00101_WT_T1n_axial_overlay.png`, `BraTSPED_00101_WT_T1c_axial_overlay.png`, `BraTSPED_00101_WT_T2f_axial_overlay.png`, `BraTSPED_00101_WT_T2w_axial_overlay.png`, `BraTSPED_00101_WT_T1c_multiplanar_3x3_overlay.png` (Whole Tumor mask)
  * `BraTSPED_00101_CC_T1c_axial_overlay.png`, `BraTSPED_00101_CC_T1c_multiplanar_3x3_overlay.png` (Cystic Component mask)
  * `BraTSPED_00101_ED_T1c_axial_overlay.png`, `BraTSPED_00101_ED_T1c_multiplanar_3x3_overlay.png` (Peritumoral Edema mask)

* **Anatomical Visualization:**
  * `BraTSPED_00101_combined_tumor_anatomy.png` (Multiplanar overlays with quantitative volume table and top SynthSeg overlap summary)

---

### 2. Original MRI Observations by Sequence

* **T1n (Native Non-Contrast):**
  * Observed on `BraTSPED_00101_T1n_axial_collage.png`, `BraTSPED_00101_T1n_coronal_collage.png`, and `BraTSPED_00101_T1n_sagittal_collage.png`.
  * Demonstrates a large hypointense to isointense expansive mass centered in the left deep nuclear region (thalamus and basal ganglia) extending into the left medial temporal lobe, insula, and adjacent internal capsule.
  * Internal signal heterogeneity is present with focal subcortical hypointensities.
  * No intrinsic macroscopic high T1 signal is observed to suggest hyperacute/subacute blood products.

* **T1c (Post-Contrast):**
  * Observed on `BraTSPED_00101_T1c_axial_collage.png`, `BraTSPED_00101_T1c_coronal_collage.png`, `BraTSPED_00101_T1c_sagittal_collage.png`, and `BraTSPED_00101_T1c_multiplanar_3x3.png`.
  * Comparing T1n with T1c demonstrates heterogeneous, moderate to avid internal enhancement.
  * The enhancement pattern is solid-nodular and irregular, located predominantly in the medial/thalamic portion of the mass (`BraTSPED_00101_T1c_multiplanar_3x3.png`, Coronal 111, Sagittal 102).
  * Peripheral and non-enhancing infiltrative components extend lateral and anterior to the central enhancing region into the left insula and cerebral white matter.

* **T2w (T2-Weighted):**
  * Observed on `BraTSPED_00101_T2w_axial_collage.png`, `BraTSPED_00101_T2w_coronal_collage.png`, and `BraTSPED_00101_T2w_multiplanar_3x3.png`.
  * Mass is diffusely T2-hyperintense with internal structural heterogeneity and subtle microcystic or necrotic foci.
  * Significant local mass effect compresses the left lateral ventricle and third ventricle.

* **T2f (T2-FLAIR):**
  * Observed on `BraTSPED_00101_T2f_axial_collage.png`, `BraTSPED_00101_T2f_coronal_collage.png`, and `BraTSPED_00101_T2f_multiplanar_3x3.png`.
  * The lesion exhibits intense T2-FLAIR hyperintensity involving the left thalamus, internal/external capsules, insular cortex, and subcortical white matter.
  * Periventricular T2-FLAIR hyperintensity is visible surrounding the dilated right frontal and occipital horns, consistent with transependymal CSF resorption secondary to hydrocephalus.

---

### 3. Lesion Location, Morphology, and Apparent Extent

* **Primary Location & Laterality:**
  * Epicenter is on the **left side**, centered in the left deep nuclear structures (left thalamus and basal ganglia), supported by patient-left burned-in markers (L) on `BraTSPED_00101_T1n_axial_collage.png` and authoritative centroid offset (-24.31 mm).
* **Anatomical Boundaries & Extent:**
  * Extends laterally into the left internal capsule, external capsule, left insular cortex, and superior temporal white matter (`BraTSPED_00101_T1n_coronal_collage.png` Coronal 99-118).
  * Extends medially to efface the third ventricle and cross near the midline (`BraTSPED_00101_T1n_axial_collage.png` Axial 54-68).
  * Extends inferiorly toward the left ventral diencephalon and midbrain cerebral peduncle (`BraTSPED_00101_T1n_coronal_collage.png` Coronal 109-118).
  * Superiorly extends into the left corona radiata / deep cerebral white matter.

---

### 4. Signal and Enhancement Characteristics

* **Signal Intensity:** T1-hypointense to isointense, T2/FLAIR diffusely hyperintense.
* **Contrast Enhancement Pattern:** Present. Marked internal heterogeneous nodular and solid enhancement on T1c (`BraTSPED_00101_T1c_axial_collage.png` Axial 57-76), accompanied by surrounding non-enhancing infiltrative tumor components.

---

### 5. Cystic/Necrotic/Solid Components

* **Cystic / Necrotic Components:** Present. Small internal non-enhancing T1-hypointense / T2-hyperintense microcystic/necrotic areas are visible within the central mass on T1c and T2w images (`BraTSPED_00101_T1c_multiplanar_3x3.png`, `BraTSPED_00101_matched_axial_comparison_v3.png`).
* **Solid Components:** The mass is predominantly solid and infiltrative.

---

### 6. Edema and Mass Effect

* **Edema:** Present (minimal peritumoral vasogenic T2-FLAIR hyperintensity surrounding the expansive infiltrative mass, difficult to completely separate from non-enhancing tumor tissue).
* **Mass Effect:** Present. Severe mass effect is observed with effacement of the third ventricle, lateral displacement and compression of the left lateral ventricle, compression of the left midbrain cerebral peduncle, and left ambient cistern crowding (`BraTSPED_00101_T1n_axial_collage.png` Axial 50-68).
* **Ventricular Assessment (Separate Required Statements):**
  * *Local Ventricular Compression/Effacement:* Severe effacement of the third ventricle and complete compression/displacement of the left lateral ventricle body and temporal horn (`BraTSPED_00101_T1n_axial_collage.png`).
  * *CSF Pathway Obstruction:* Third ventricle and aqueductal inflow are compressed/obstructed by the left thalamic mass.
  * *Ventricular Dilatation:* Dilatation of the contralateral (right) lateral ventricle, including the right frontal horn, temporal horn, and occipital horn, is clearly visible (`BraTSPED_00101_T1n_axial_collage.png` Axial 54-76).
  * *Transependymal Signal:* Periventricular high T2-FLAIR signal surrounds the dilated right lateral ventricle (`BraTSPED_00101_T2f_axial_collage.png` Axial 68-83).
* **Hydrocephalus:** Present. Obstructive ventriculomegaly with right lateral ventricle dilatation and transependymal CSF migration secondary to third-ventricle obstruction.
* **Hemorrhage:** Macroscopic blood products absent on T1n–T1c comparison (no intrinsic T1 hyperintensity on pre-contrast T1n). Microhemorrhage is not assessable due to missing SWI/T2* sequences.

---

### 7. Midline Shift Effect

* **Midline Shift:** Present. Moderate rightward shift of the septum pellucidum and third ventricle across the midline, measured at approximately 4–6 mm on axial images (`BraTSPED_00101_T1n_axial_collage.png` Axial 61-72).

---

### 8. Segmentation Overlay Observations

* **Model-Derived Labels (nnU-Net):**
  * **ET (Enhancing Tumor):** Model-predicted volume 31.248 mL. Captures the central heterogeneous enhancing core in the left thalamus (`BraTSPED_00101_ET_T1c_axial_overlay.png`).
  * **NET (Non-Enhancing Tumor):** Model-predicted volume 71.096 mL. Encompasses the non-enhancing infiltrative T2/FLAIR hyperintense expansion in the left temporal lobe, insula, and cerebral white matter (`BraTSPED_00101_NET_T1n_axial_overlay.png`).
  * **WT (Whole Tumor):** Model-predicted total volume 102.625 mL.
  * **CC (Cystic Component):** Model-predicted volume 0.238 mL (`BraTSPED_00101_CC_T1c_axial_overlay.png`). Captures tiny non-enhancing foci in the left thalamic core.
  * **ED (Peritumoral Edema):** Model-predicted volume 0.043 mL (`BraTSPED_00101_ED_T1c_axial_overlay.png`). 

---

### 9. Anatomical Visualization Observations

* **SynthSeg Region Overlap Summary (from `BraTSPED_00101_combined_tumor_anatomy.png`):**
  * Left cerebral white matter: 44.607 mL (43.47% of WT)
  * Left thalamus: 17.165 mL (16.73% of WT; occupies 92.99% of left thalamic volume)
  * Left superior temporal cortex (`ctx-lh-superiortemporal`): 8.907 mL (8.68% of WT)
  * Left insular cortex (`ctx-lh-insula`): 5.760 mL (5.61% of WT)
  * Left ventral diencephalon (`left ventral DC`): 4.789 mL (4.67% of WT)
* *Interpretation Note:* Anatomical overlap demonstrates spatial correspondence with automated atlas labels but does not independently establish histological tissue invasion.

---

### 10. Cross-Sequence Synthesis and Provisional Imaging Pattern

* **Synthesized Findings:**
  Large, expansive, expansile mass centered in the left thalamo-capsular / deep nuclear region with lateral infiltration into the left insula and temporal white matter. The mass exhibits heterogeneous T1 hypointensity, diffuse T2/FLAIR hyperintensity, central irregular nodular enhancement, minor internal necrotic/microcystic foci, significant local mass effect, third-ventricle compression, rightward midline shift, and secondary obstructive hydrocephalus.
* **Provisional Radiologic Pattern:**
  Deep nuclear / thalamo-capsular infiltrative neuroepithelial mass pattern (differential considerations include high-grade glioma / diffuse midline glioma pattern vs. aggressive low-grade deep neuroepithelial tumor). Radiologic impression only, not a histopathologic or molecular diagnosis.

---

### 11. Image Quality, Uncertainty, and Limitations

* Image quality is adequate across all supplied sequences.
* SWI / gradient echo images were not provided; susceptibility-sensitive microhemorrhage or calcification cannot be evaluated.
* DWI / ADC maps were not provided; diffusion restriction cannot be assessed.

---

### 12. Items Requiring Radiologist Verification

* Confirmation of exact midline shift measurement (mm).
* Verification of surgical target boundaries within the left thalamic enhancing core vs. non-enhancing temporal expansion.
* Correlation with clinical presentation and advanced imaging (DWI/perfusion/MRS) if available.

---

### 13. Reference-Report Comparison

No radiologist reference report was supplied with this case.