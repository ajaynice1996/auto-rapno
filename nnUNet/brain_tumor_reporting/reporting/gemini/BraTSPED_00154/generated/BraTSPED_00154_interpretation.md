# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following image files were supplied and evaluated for case **BraTSPED_00154**:

1. **`BraTSPED_00154_matched_axial_comparison_v3.png`**: Original axial MRI multi-sequence comparison showing 22 slice levels across four rows (Row 1: T1n, Row 2: T1c, Row 3: T2f, Row 4: T2w). Primary unsegmented MRI evidence.
2. **`BraTSPED_00154_T1n_axial_collage.png`**: Original native T1-weighted axial collage (24 slices). Primary evidence for baseline signal, anatomy, and hemorrhage assessment.
3. **`BraTSPED_00154_T1c_axial_collage.png`**: Original post-contrast T1-weighted axial collage (24 slices). Primary evidence for contrast enhancement and vascular structures.
4. **`BraTSPED_00154_T2f_axial_collage.png`**: Original T2-FLAIR axial collage (24 slices). Primary evidence for hyperintense tumor signal and peritumoral abnormality.
5. **`BraTSPED_00154_T1c_multiplanar_3x3.png`**: Original post-contrast T1-weighted multiplanar display (3 axial, 3 coronal, 3 sagittal views). Multiplanar reference for anatomical boundaries.
6. **`BraTSPED_00154_combined_tumor_anatomy.png`**: Quantitative summary figure containing original T1n views, model-derived overlays, structured volumetric measurements table, and top SynthSeg anatomical overlap table.
7. **`BraTSPED_00154_WT_T1c_axial_overlay.png`**: Whole Tumor (WT) segmentation overlay on T1c axial series.
8. **`BraTSPED_00154_NET_T2f_axial_overlay.png`**: Non-Enhancing Tumor (NET) segmentation overlay on T2-FLAIR axial series.
9. **`BraTSPED_00154_WT_T1c_multiplanar_3x3_overlay.png`**: WT multiplanar segmentation overlay on T1c.
10. **`BraTSPED_00154_NET_T1c_axial_overlay.png`**: NET segmentation overlay on T1c axial series.

---

## 2. Original MRI observations by sequence

* **T1n (Native T1-weighted)** (`BraTSPED_00154_T1n_axial_collage.png`, `BraTSPED_00154_matched_axial_comparison_v3.png`): Demonstrates a moderately expansile, diffusely T1-hypointense to mildly isointense lesion centered in the left mesial temporal and temporo-occipital region. There is no intrinsic hyperintensity on T1n to suggest macroscopic intrinsic blood products or subacute hemorrhage.
* **T1c (Post-contrast T1-weighted)** (`BraTSPED_00154_T1c_axial_collage.png`, `BraTSPED_00154_T1c_multiplanar_3x3.png`, `BraTSPED_00154_matched_axial_comparison_v3.png`): Direct comparison between T1n and T1c shows no convincing solid, nodular, or rim-like contrast enhancement within the lesion core or along its margins. Normal vascular structures and choroid plexus enhance appropriately.
* **T2f (T2-FLAIR)** (`BraTSPED_00154_T2f_axial_collage.png`, `BraTSPED_00154_matched_axial_comparison_v3.png`): Demonstrates a large, well-defined to mildly infiltrative area of diffuse T2-FLAIR hyperintensity involving the left mesial temporal cortex, hippocampus, parahippocampal gyrus, fusiform gyrus, and extending posteriorly into the left occipital periventricular white matter. Cortical gyral expansion is noted without marked central cystic degeneration.
* **T2w (T2-weighted)** (`BraTSPED_00154_matched_axial_comparison_v3.png`, Row 4): Shows uniform T2 hyperintensity congruent with the FLAIR abnormality, expanding the left temporal-occipital structures.

---

## 3. Lesion location, morphology, and apparent extent

* **Epicenter and laterality**: Centered in the **left** temporo-occipital region, specifically involving the mesial temporal structures (hippocampus, parahippocampal gyrus, fusiform gyrus) with extension into the left occipital white matter (`BraTSPED_00154_T1n_axial_collage.png`, `BraTSPED_00154_T2f_axial_collage.png`). Laterality is confirmed as patient left by the burned-in `L` orientation markers on axial panels.
* **Morphology and margins**: Expansile cortical-subcortical mass with ill-defined to moderately circumscribed margins. Gyral expansion is evident along the inferior and mesial left temporal lobe.
* **Deep grey and adjacent structure involvement**: Overlaps white matter and cortex without primary thalamic or basal ganglia destruction, although it abuts the optic radiation and posterior cerebral white matter tracts.

---

## 4. Signal and enhancement characteristics

* **Signal pattern**: Predominantly T1 hypointense and homogenously to heterogeneously T2/FLAIR hyperintense (`BraTSPED_00154_T1n_axial_collage.png`, `BraTSPED_00154_T2f_axial_collage.png`).
* **Enhancement pattern**: **Absent**. Direct sequence comparison between T1n and T1c demonstrates no abnormal tumor contrast enhancement (`BraTSPED_00154_T1c_axial_collage.png`).

---

## 5. Cystic/necrotic/solid components

* **Cystic or necrotic components**: **Absent**. The lesion displays solid and diffuse infiltrative signal properties without central liquefactive necrosis, fluid-fluid levels, or encapsulated cystic cavities (`BraTSPED_00154_T1n_axial_collage.png`, `BraTSPED_00154_T2f_axial_collage.png`).

---

## 6. Edema and mass effect

* **Peritumoral edema**: **Absent or unseparable** from infiltrative non-enhancing tumor tissue. The entire area of T2/FLAIR hyperintensity corresponds to the non-enhancing expansile lesion itself rather than a surrounding halo of finger-like vasogenic edema (`BraTSPED_00154_T2f_axial_collage.png`).
* **Mass effect**: **Present**. Mild local mass effect is observed with mild effacement of adjacent sulci and mild local compression of the left temporal horn and occipital horn of the left lateral ventricle (`BraTSPED_00154_T2f_axial_collage.png`, `BraTSPED_00154_T1c_multiplanar_3x3.png`).
* **Hydrocephalus**: **Absent**. There is no upstream lateral or third ventricular dilatation, and no CSF flow pathway obstruction.
* **Required separate ventricular statements**:
  * Local ventricular compression or effacement: **Present** (mild effacement of the left temporal horn and left lateral ventricle atrium/occipital horn).
  * Third-ventricle, aqueduct, or fourth-ventricle obstruction: **Absent**.
  * Temporal-horn or lateral-ventricle dilatation: **Absent**.
  * Transependymal T2/FLAIR signal: **Absent**.

---

## 7. Midline shift effect

* **Midline shift**: **Absent**. The septum pellucidum and third ventricle remain on the anatomical midline (`BraTSPED_00154_T1c_multiplanar_3x3.png`, `BraTSPED_00154_T2f_axial_collage.png`).

---

## 8. Segmentation overlay observations

*(Model-derived computational labels — not histopathological proof)*

* **Overlay alignment**: NET and WT segmentation masks align tightly with the FLAIR and T1c hyperintense expansile signal abnormality in the left temporal-occipital region (`BraTSPED_00154_WT_T1c_axial_overlay.png`, `BraTSPED_00154_NET_T2f_axial_overlay.png`).
* **Component distributions**:
  * Enhancing Tumor (ET): 0.000 mL (Absent)
  * Non-Enhancing Tumor (NET): 76.516 mL (Present)
  * Cavity / Cystic Component (CC): 0.000 mL (Absent)
  * Peritumoral Edema (ED): 0.000 mL (Absent)
  * Tumor Core (TC = ET + NET + CC): 76.516 mL
  * Whole Tumor (WT = TC + ED): 76.516 mL

---

## 9. Anatomical visualization observations

*(Spatial correspondence based on atlas alignment — not proof of invasion)*

According to the structured summary table (`BraTSPED_00154_combined_tumor_anatomy.png`), the primary anatomical overlaps for Whole Tumor (WT) are:
1. **Left cerebral white matter**: 25.609 mL (33.47% of tumor)
2. **ctx-lh-fusiform**: 10.666 mL (13.94% of tumor)
3. **ctx-lh-lingual**: 6.835 mL (8.93% of tumor)
4. **Left hippocampus**: 5.929 mL (7.75% of tumor)
5. **ctx-lh-parahippocampal**: 3.592 mL (4.69% of tumor)

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Primary site and laterality**: Left mesial temporal and temporo-occipital region.
* **Imaging features**: Diffusely expansile, non-enhancing, non-necrotic, solid-appearing T1-hypointense and T2/FLAIR-hyperintense mass without surrounding vasogenic edema or significant mass effect.
* **Provisional imaging pattern**: Non-enhancing diffuse low-grade glioma pattern / non-enhancing infiltrative glioneuronal or astrocytic pattern (*radiologic impression, not histopathologic diagnosis*).
* **Differential considerations**: Diffuse low-grade glioma (e.g., diffuse astrocytoma), ganglioglioma (non-enhancing variant), or low-grade neuroepithelial lesion.

---

## 11. Image quality, uncertainty, and limitations

* **Image quality**: Good baseline resolution and signal-to-noise across available sequences.
* **Limitations**: Lack of susceptibility-weighted imaging (SWI/T2*) prevents evaluation of microhemorrhages or subtle calcifications. Diffusion-weighted imaging (DWI) is not provided in this batch to assess microstructural cellularity/diffusion restriction.

---

## 12. Items requiring radiologist verification

1. Confirmation of complete absence of faint enhancement on high-resolution T1c sequences.
2. Verification of mesial temporal lobe anatomical boundaries (hippocampus vs. parahippocampal involvement).
3. Assessment for microscopic hemorrhage or calcification if SWI/CT becomes available.
4. Final clinical and radiologic correlation.