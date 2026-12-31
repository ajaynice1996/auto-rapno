# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following input images were directly inspected for subject **BraTSPED_00115**:

* **Original MRI (Unsegmented):**
  * `BraTSPED_00115_matched_axial_comparison_v3.png`: 4-row multi-sequence axial montage displaying aligned slices across T1n, T1c, T2-FLAIR (T2f), and T2w sequences (axial levels Z=4 to Z=70).
  * `BraTSPED_00115_T1n_axial_collage.png`: 24-slice axial collage of non-contrast T1-weighted images.
  * `BraTSPED_00115_T1c_axial_collage.png`: 24-slice axial collage of post-contrast T1-weighted images.
  * `BraTSPED_00115_T2f_axial_collage.png`: 24-slice axial collage of T2-FLAIR images.
  * `BraTSPED_00115_T1c_multiplanar_3x3.png`: 3×3 multiplanar original post-contrast T1 grid showing axial (slices 29, 37, 45), coronal (slices 95, 100, 105), and sagittal (slices 117, 124, 131) views.

* **Segmentation overlays & anatomical visualizations:**
  * `BraTSPED_00115_combined_tumor_anatomy.png`: Anatomical reference visualizer containing 3-plane T1n images, color-coded segmentation overlays, volumetric summary table, and top SynthSeg regional overlap table.
  * `BraTSPED_00115_WT_T1c_axial_overlay.png`: Cyan whole tumor (WT) segmentation mask overlaid on axial T1c collage.
  * `BraTSPED_00115_ET_T1c_axial_overlay.png`: Red enhancing tumor (ET) segmentation mask overlaid on axial T1c collage.
  * `BraTSPED_00115_NET_T2f_axial_overlay.png`: Green non-enhancing tumor (NET) segmentation mask overlaid on axial T2-FLAIR collage.
  * `BraTSPED_00115_WT_T1c_multiplanar_3x3_overlay.png`: Multiplanar 3×3 WT overlay on T1c images.

* **Absence of unsupplied sequences:**
  * Gradient echo (GRE), Susceptibility Weighted Imaging (SWI), Diffusion Weighted Imaging (DWI/ADC), Perfusion (DSC/ASL), and MR Spectroscopy are absent from the supplied input batch.
  * Image 17 or any unnamed outside panels were not supplied and are not assumed.

---

## 2. Original MRI observations by sequence

* **T1n (Native T1-weighted):**
  * Observed on `BraTSPED_00115_T1n_axial_collage.png` and `BraTSPED_00115_matched_axial_comparison_v3.png` (Row 1).
  * Demonstrates a large, diffusely expansile intra-axial mass centered within the brainstem (primarily pons extending superiorly into the midbrain and inferiorly toward the upper medulla).
  * The lesion exhibits homogeneous to slightly heterogeneous intrinsic T1 hypointensity relative to surrounding normal brainstem structures.
  * No areas of intrinsic T1 hyperintensity (such as subacute blood products or melanin) are identified within the mass.

* **T1c (Post-contrast T1-weighted):**
  * Observed on `BraTSPED_00115_T1c_axial_collage.png` and `BraTSPED_00115_T1c_multiplanar_3x3.png`.
  * The vast majority of the expansile brainstem mass demonstrates no significant contrast enhancement (predominantly non-enhancing T1-hypointense mass).
  * A tiny, faint, subtle focus of enhancement is detectable at the superior right pontomesencephalic / ventral diencephalic junction (axial levels 61–64).
  * No prominent ring enhancement, thick nodular enhancement, or central necrotic enhancement rim is seen.

* **T2w (T2-weighted):**
  * Observed on `BraTSPED_00115_matched_axial_comparison_v3.png` (Row 4).
  * Shows diffuse, marked T2 hyperintensity involving the enlarged brainstem, causing ventral bulging into the prepontine cistern and dorsal displacement/effacement of the fourth ventricle.

* **T2-FLAIR (T2-FLAIR weighted):**
  * Observed on `BraTSPED_00115_T2f_axial_collage.png` and `BraTSPED_00115_matched_axial_comparison_v3.png` (Row 3).
  * Conspicuously delineates extensive, bright, diffuse T2-FLAIR hyperintensity causing severe expansile enlargement of the pons, midbrain, and extension into the right middle cerebellar peduncle, right cerebellar white matter, and right diencephalon/ventral DC.
  * Margins of signal abnormality taper infiltratively into adjacent neural parenchyma.

---

## 3. Lesion location, morphology, and apparent extent

* **Primary Site & Epicenter:** Intra-axial posterior fossa mass centered primarily in the **brainstem (pons)** with slight right-sided laterality preference (centroid offset 5.35 mm patient right).
* **Anatomical Extent:**
  * **Cranial extension:** Extends superiorly through the pontomesencephalic junction into the midbrain (tegmentum and cerebral peduncles) and right ventral diencephalon / thalmo-ventral DC.
  * **Caudal extension:** Extends inferiorly to the pontomedullary junction.
  * **Lateral extension:** Extends laterally into the right middle cerebellar peduncle and adjacent right cerebellar white matter and cortex.
  * **Anterior extension:** Expands ventrally, engulfing/flattening the prepontine cistern and abutting the basilar artery.
  * **Posterior extension:** Displaces the pontine tegmentum dorsally, compressing and narrowing the fourth ventricle.

---

## 4. Signal and enhancement characteristics

* **Signal Intensity:** Diffusely T1 hypointense, T2 hyperintense, and T2-FLAIR hyperintense throughout the expanded brainstem.
* **Enhancement Pattern:**
  * **Enhancement status:** **Present** (subtle/faint focus).
  * Predominantly non-enhancing diffuse pontine enlargement, but with a tiny, faint, subtle enhancement focus at the superior right midbrain/diencephalic apex ( axial levels 61–64 on T1c).
  * ET volume measures 0.024 mL in the quantitative summary.

---

## 5. Cystic, necrotic, and solid components

* **Cyst or Necrosis status:** **Absent**.
* **Visual appearance:** The lesion is entirely solid and diffusely infiltrative. No macroscopic CSF-like fluid cavity, fluid-fluid levels, or non-enhancing necrotic cavity with peripheral enhancement are observed on T1n, T1c, or T2-FLAIR images.

---

## 6. Edema and mass effect

* **Edema status:** **Absent** (or not distinct from intrinsic infiltrative tumor).
  * The T2/FLAIR hyperintensity corresponds directly to the infiltrative, expanded tumor mass itself (NET). There is no separate surrounding finger-like vasogenic edema halo extending into hemispheric white matter.
* **Mass Effect status:** **Present**.
  * Prominent expansile mass effect with effacement of the prepontine cistern, interpeduncular cistern, and perimesencephalic cisterns.
  * Marked compression, narrowing, and partial effacement of the fourth ventricle.
* **Hydrocephalus status:** **Absent**.
  * Despite fourth ventricle narrowing from local mass effect, there is no upstream dilatation of the lateral ventricles, third ventricle, or temporal horns. No transependymal T2-FLAIR signal migration is present.

---

## 7. Hemorrhage and midline shift effect

* **Hemorrhage status:** **Macroscopic blood products absent on T1n–T1c**.
  * Intrinsic T1 signal on T1n (`BraTSPED_00115_T1n_axial_collage.png`) shows no high-signal foci of acute/subacute hemorrhage.
  * *Microhemorrhage note:* SWI/T2* gradient sequences were not supplied, so microhemorrhage/petechial blood products are not assessable on the supplied images.
* **Midline Shift status:** **Absent**.
  * Supratentorial midline structures (septum pellucidum, third ventricle) are centered along the midline without lateral displacement.

---

## 8. Segmentation overlay observations

* **ET Overlay (`BraTSPED_00115_ET_T1c_axial_overlay.png`):**
  * Displays a tiny red focal mask (0.024 mL, 24 voxels) at axial level Z=61–64, aligned with the subtle focal T1c brightness at the superior apex of the mass.
* **NET Overlay (`BraTSPED_00115_NET_T2f_axial_overlay.png`):**
  * Displays a large green mask (34.948 mL) covering the diffuse T2-FLAIR hyperintense expanded pons, midbrain, and right cerebellar peduncle.
* **WT Overlay (`BraTSPED_00115_WT_T1c_axial_overlay.png` and `BraTSPED_00115_WT_T1c_multiplanar_3x3_overlay.png`):**
  * Cyan whole tumor mask (34.972 mL) accurately bounds the expansile brainstem lesion in three orthogonal planes.

---

## 9. Anatomical visualization observations

* **SynthSeg Regional Overlap Summary (`BraTSPED_00115_combined_tumor_anatomy.png`):**
  * **Brain-stem:** 21.833 mL (62.43% of tumor volume; 67.69% of region occupied).
  * **Right cerebellum white matter:** 4.230 mL (12.10% of tumor volume).
  * **CSF (cisternal/ventricular space effacement):** 3.843 mL (10.99% of tumor volume).
  * **Right cerebellum cortex:** 1.575 mL (4.50% of tumor volume).
  * **Right ventral DC (diencephalon):** 1.338 mL (3.83% of tumor volume).
* Spatial overlap confirms a primary brainstem epicenter with extension into the right cerebellar hemisphere/peduncle and right ventral diencephalon.

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Cross-Sequence Synthesis:**
  * Diffusely expansile intra-axial brainstem mass centered in the pons with rightward extension (midbrain, right cerebellar peduncle, right ventral diencephalon).
  * Diffuse T1 hypointensity, T2/FLAIR hyperintensity, predominantly non-enhancing with only a tiny, faint focal enhancement focus at the superior margin.
  * Absence of cyst/necrosis, absence of vasogenic edema halo, absent macroscopic hemorrhage, and absent hydrocephalus.
* **Provisional Radiologic Pattern:**
  * Imaging pattern matches **diffuse midline glioma / diffuse intrinsic pontine glioma (DIPG) pattern** (radiologic impression, not histopathologic or molecular diagnosis).
  * Differential considerations for circumscribed dorsal/exophytic components or lower-grade brainstem lesions include brainstem astrocytoma / low-grade glioma pattern.

---

## 11. Image quality, uncertainty, and limitations

* **Image Quality:** Good clarity and alignment across T1n, T1c, T2w, and T2-FLAIR sequences.
* **Limitations:**
  * Absence of DWI/ADC maps prevents assessment of cellularity/restricted diffusion.
  * Absence of SWI/T2* prevents assessment of subtle microhemorrhage or calcification.
  * Absence of MRS or perfusion imaging limits advanced physiological characterization.
  * Definitive histopathology, WHO grade, and molecular markers (such as H3 K27M) cannot be established from imaging alone and require tissue confirmation.

---

## 12. Items requiring radiologist verification

1. Confirm subtle faint enhancement focus at the superior apex (axial 61–64) versus non-enhancing status.
2. Confirm posterior fossa extent across pontomesencephalic junction, right middle cerebellar peduncle, and upper medulla.
3. Verify absence of hydrocephalus despite local fourth ventricular compression.
4. Confirm lack of supratentorial midline shift.

---

## 13. Reference-report comparison

*(No radiologist-authored reference report was supplied for this case input).*