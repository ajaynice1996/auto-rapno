# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed
The following 10 image files were supplied and evaluated for case **BraTSPED_00003**:

* **Original MRI without overlays (Primary Evidence):**
  * `BraTSPED_00003_matched_axial_comparison_v3.png`: Co-registered multi-sequence axial series displaying T1n, T1c, T2f, and T2w sequences across axial levels (Z=0 to Z=121).
  * `BraTSPED_00003_T1n_axial_collage.png`: Native T1-weighted axial series.
  * `BraTSPED_00003_T1c_axial_collage.png`: Contrast-enhanced post-gadolinium T1-weighted axial series.
  * `BraTSPED_00003_T2f_axial_collage.png`: T2-FLAIR axial series.
  * `BraTSPED_00003_T1c_multiplanar_3x3.png`: T1c multiplanar reconstruction (axial, coronal, sagittal planes).

* **Model-Derived Segmentation Overlays (Secondary Evidence):**
  * `BraTSPED_00003_WT_T1c_axial_overlay.png`: Whole Tumor (WT) mask overlaid on axial T1c images.
  * `BraTSPED_00003_ET_T1c_axial_overlay.png`: Enhancing Tumor (ET) mask overlaid on axial T1c images.
  * `BraTSPED_00003_NET_T2f_axial_overlay.png`: Non-Enhancing Tumor (NET) mask overlaid on axial T2-FLAIR images.
  * `BraTSPED_00003_ED_T1c_axial_overlay.png`: Peritumoral Edema (ED) mask overlaid on axial T1c images.

* **Anatomical Context & Visualization:**
  * `BraTSPED_00003_combined_tumor_anatomy.png`: Multiplanar T1n images paired with color-coded tumor mask overlays and automated SynthSeg anatomical overlap summary tables.

---

## 2. Original MRI observations by sequence

### Native T1-weighted (T1n)
* **Observed on original MRI:** (`BraTSPED_00003_T1n_axial_collage.png`, `BraTSPED_00003_matched_axial_comparison_v3.png`)
  * Demonstrates a well-circumscribed, homogenously to mildly heterogeneously hypointense intra-axial mass located in the left frontoparietal / precentral cortex and adjacent subcortical white matter.
  * No intrinsic macroscopic T1 hyperintensity is seen within or surrounding the lesion to indicate subacute blood products.

### Post-contrast T1-weighted (T1c)
* **Observed on original MRI:** (`BraTSPED_00003_T1c_axial_collage.png`, `BraTSPED_00003_T1c_multiplanar_3x3.png`)
  * Displays strong, vivid, predominantly solid enhancement throughout the mass relative to native T1n images.
  * Lesion margins are relatively crisp and well-demarcated along its cortical and subcortical borders.

### T2-weighted (T2w)
* **Observed on original MRI:** (`BraTSPED_00003_matched_axial_comparison_v3.png`)
  * The lesion exhibits moderate-to-high T2 signal hyperintensity compared to adjacent uninvolved cerebral cortex.

### T2-FLAIR (T2f)
* **Observed on original MRI:** (`BraTSPED_00003_T2f_axial_collage.png`)
  * The lesion demonstrates hyperintense FLAIR signal.
  * A thin halo/rim of surrounding T2-FLAIR hyperintensity extends into the adjacent left subcortical white matter, consistent with mild vasogenic edema.

---

## 3. Lesion location, morphology, and apparent extent

* **Epicenter & Laterality:**
  * **Observed on original MRI:** Locked to burned-in image markers (L) and location coordinates (centroid offset -41.07 mm), the epicenter is located in the **left precentral cortex and adjacent subcortical white matter**.
* **Morphology & Extent:**
  * The mass expands the left precentral gyrus with gyral distortion.
  * Extends posteriorly into the anterior margin of the postcentral gyrus and medially into the subcortical white matter of the left frontal lobe.

---

## 4. Signal and enhancement characteristics

* **Signal:** T1 hypointense, T2 hyperintense, and T2-FLAIR hyperintense relative to normal gray matter.
* **Enhancement:** Present. The mass exhibits robust, intense, predominantly solid enhancement on T1c compared directly to T1n (`BraTSPED_00003_T1c_axial_collage.png` vs. `BraTSPED_00003_T1n_axial_collage.png`).

---

## 5. Cystic/necrotic/solid components

* **Cyst or necrosis:** Absent on visual evaluation of original MRI.
  * The lesion appears solid throughout without fluid-attenuating cystic cavities or central necrotic breakdown visible on T1c or T2-FLAIR (`BraTSPED_00003_T1c_multiplanar_3x3.png`, `BraTSPED_00003_T2f_axial_collage.png`).
  * (Quantitative CC volume = 0.000 mL).

---

## 6. Edema and mass effect

* **Edema:** Present. Mild, focal T2-FLAIR hyperintensity is present in the subcortical white matter immediately adjacent to the tumor margin (`BraTSPED_00003_T2f_axial_collage.png`).
* **Mass effect:** Present. Local gyral expansion and effacement of adjacent cortical sulci in the left precentral region (`BraTSPED_00003_T1c_multiplanar_3x3.png`). No compression or displacement of the lateral ventricles is observed.
* **Hydrocephalus:** Absent. Ventricles are normal in size and configuration; no aqueductal, third-ventricle, or fourth-ventricle obstruction is present, and no upstream ventricular enlargement or transependymal signal is seen.

---

## 7. Midline shift effect

* **Midline shift:** Absent. The septum pellucidum and third ventricle remain strictly on the anatomical midline (`BraTSPED_00003_T1c_multiplanar_3x3.png`).

---

## 8. Segmentation overlay observations

* **Suggested by model overlays:**
  * `BraTSPED_00003_WT_T1c_axial_overlay.png` (WT): Encloses the mass in the left frontoparietal cortex/subcortex.
  * `BraTSPED_00003_ET_T1c_axial_overlay.png` (ET): Accurately captures the solid enhancing mass core.
  * `BraTSPED_00003_NET_T2f_axial_overlay.png` (NET): Outlines small non-enhancing or lower-signal peripheral/deep margins.
  * `BraTSPED_00003_ED_T1c_axial_overlay.png` (ED): Captures the minor perilesional white-matter rim corresponding to peritumoral edema.

---

## 9. Anatomical visualization observations

* **Suggested by anatomical visualizations:** (`BraTSPED_00003_combined_tumor_anatomy.png`)
  * **Top Overlap Regions (Whole Tumor):**
    1. `ctx-lh-precentral`: 6.511 mL (39.22% of tumor)
    2. `left cerebral white matter`: 4.712 mL (28.38% of tumor)
    3. `ctx-lh-postcentral`: 2.486 mL (14.97% of tumor)
    4. `CSF`: 1.943 mL (11.70% of tumor)
    5. `ctx-lh-supramarginal`: 0.544 mL (3.28% of tumor)
  * Overlap values reflect automated atlas alignment and confirm a left motor cortex / precentral cortical-subcortical epicenter.

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Summary of Mandatory Features:**
  * **Enhancement:** Present (solid, intense).
  * **Cyst or necrosis:** Absent.
  * **Edema:** Present (mild, focal perilesional white matter T2/FLAIR hyperintensity).
  * **Mass effect:** Present (local sulcal effacement).
  * **Hydrocephalus:** Absent.
  * **Hemorrhage:** Macroscopic blood products absent on T1n–T1c; microhemorrhage not assessable (no SWI/T2* sequence provided).
  * **Midline shift:** Absent.

* **Provisional Imaging Pattern:**
  * Well-circumscribed, solid, vividly enhancing cortical-subcortical mass in the left precentral gyrus with mild perilesional edema and local sulcal mass effect.
  * *Radiologic Differential Considerations (not histopathologic diagnosis):*
    * Pleomorphic xanthoastrocytoma (PXA) / cortical low-grade neuroepithelial tumor pattern
    * Ganglioglioma pattern
    * Well-circumscribed high-grade neuroepithelial lesion / solitary metastasis pattern (less likely given sharp margins and limited edema, but cannot be excluded on imaging alone).
  * *Note on Grade:* World Health Organization (WHO) CNS tumor grade and molecular diagnosis cannot be established from imaging alone.

---

## 11. Image quality, uncertainty, and limitations

* **Image Quality:** Multi-sequence axial collages and multiplanar reconstructions provide clear visualization of lesion anatomy, margins, and enhancement characteristics.
* **Limitations:**
  * Lack of susceptibility-weighted imaging (SWI/T2*) precludes assessment of microhemorrhage or subtle calcifications.
  * Lack of diffusion-weighted imaging (DWI), magnetic resonance spectroscopy (MRS), or perfusion MRI limits further microstructural characterization.
  * Patient age and clinical history were not provided.

---

## 12. Items requiring radiologist verification

1. Confirm solid nature versus occult microcystic degeneration within the enhancing tumor core.
2. Verify exact posterior extent across the central sulcus into the postcentral gyrus for surgical/radiation planning.
3. Review dedicated susceptibility (SWI) or diffusion (DWI) sequences if available in the primary dataset.

---

## 13. Reference-report comparison

* No external reference radiologist report was supplied for comparison in this case.