# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following 35 image files were supplied and reviewed for case **BraTSPED_00088**:

* **Original MRI (unsegmented):**
 * `BraTSPED_00088_T1n_axial_collage.png` (Axial T1n sequence)
 * `BraTSPED_00088_T1n_coronal_collage.png` (Coronal T1n sequence)
 * `BraTSPED_00088_T1n_sagittal_collage.png` (Sagittal T1n sequence)
 * `BraTSPED_00088_T1n_multiplanar_3x3.png` (Multiplanar 3x3 T1n view)
 * `BraTSPED_00088_T1c_axial_collage.png` (Axial T1c sequence)
 * `BraTSPED_00088_T1c_coronal_collage.png` (Coronal T1c sequence)
 * `BraTSPED_00088_T1c_sagittal_collage.png` (Sagittal T1c sequence)
 * `BraTSPED_00088_T1c_multiplanar_3x3.png` (Multiplanar 3x3 T1c view)
 * `BraTSPED_00088_T2w_axial_collage.png` (Axial T2w sequence)
 * `BraTSPED_00088_T2w_coronal_collage.png` (Coronal T2w sequence)
 * `BraTSPED_00088_T2w_sagittal_collage.png` (Sagittal T2w sequence)
 * `BraTSPED_00088_T2w_multiplanar_3x3.png` (Multiplanar 3x3 T2w view)
 * `BraTSPED_00088_T2f_axial_collage.png` (Axial T2-FLAIR sequence)
 * `BraTSPED_00088_T2f_coronal_collage.png` (Coronal T2-FLAIR sequence)
 * `BraTSPED_00088_T2f_sagittal_collage.png` (Sagittal T2-FLAIR sequence)
 * `BraTSPED_00088_T2f_multiplanar_3x3.png` (Multiplanar 3x3 T2-FLAIR view)
 * `BraTSPED_00088_matched_axial_comparison_v3.png` (Matched axial slice grid across T1n, T1c, T2f, T2w)

* **Segmentation Overlays (model-predicted):**
 * `BraTSPED_00088_ET_T1n_axial_overlay.png` (ET component on axial T1n)
 * `BraTSPED_00088_ET_T1c_axial_overlay.png` (ET component on axial T1c)
 * `BraTSPED_00088_ET_T2f_axial_overlay.png` (ET component on axial T2f)
 * `BraTSPED_00088_ET_T2w_axial_overlay.png` (ET component on axial T2w)
 * `BraTSPED_00088_ET_T1c_multiplanar_3x3_overlay.png` (ET component on multiplanar T1c)
 * `BraTSPED_00088_NET_T1n_axial_overlay.png` (NET component on axial T1n)
 * `BraTSPED_00088_NET_T1c_axial_overlay.png` (NET component on axial T1c)
 * `BraTSPED_00088_NET_T2f_axial_overlay.png` (NET component on axial T2f)
 * `BraTSPED_00088_NET_T2w_axial_overlay.png` (NET component on axial T2w)
 * `BraTSPED_00088_NET_T1c_multiplanar_3x3_overlay.png` (NET component on multiplanar T1c)
 * `BraTSPED_00088_WT_T1n_axial_overlay.png` (WT component on axial T1n)
 * `BraTSPED_00088_WT_T1c_axial_overlay.png` (WT component on axial T1c)
 * `BraTSPED_00088_WT_T2f_axial_overlay.png` (WT component on axial T2f)
 * `BraTSPED_00088_WT_T2w_axial_overlay.png` (WT component on axial T2w)
 * `BraTSPED_00088_WT_T1c_multiplanar_3x3_overlay.png` (WT component on multiplanar T1c)
 * `BraTSPED_00088_CC_T1c_axial_overlay.png` (CC component on axial T1c)
 * `BraTSPED_00088_CC_T1c_multiplanar_3x3_overlay.png` (CC component on multiplanar T1c)

* **Anatomical Visualization & Summary:**
 * `BraTSPED_00088_combined_tumor_anatomy.png` (Summary figure with T1n/overlay views and SynthSeg overlap table)

---

## 2. Original MRI observations by sequence

* **T1n (`BraTSPED_00088_T1n_axial_collage.png`, `BraTSPED_00088_T1n_coronal_collage.png`, `BraTSPED_00088_T1n_sagittal_collage.png`, `BraTSPED_00088_T1n_multiplanar_3x3.png`):**
 * Demonstrates a large, rounded, expansile mass centered in the right deep nuclear gray structures (thalamic / thalamo-capsular region).
 * The lesion is predominantly T1 hypointense to isointense relative to surrounding white matter, containing a central low-attenuation fluid-intensity cavity.
 * No intrinsic hyperintense T1 shortening foci indicative of macroscopic hemorrhage are identified on pre-contrast T1-weighted images.

* **T1c (`BraTSPED_00088_T1c_axial_collage.png`, `BraTSPED_00088_T1c_coronal_collage.png`, `BraTSPED_00088_T1c_sagittal_collage.png`, `BraTSPED_00088_T1c_multiplanar_3x3.png`):**
 * Demonstrates prominent, thick, irregular, nodular peripheral/rim enhancement surrounding a non-enhancing central necrotic cavity.
 * Direct comparison between T1n and T1c confirms true post-contrast enhancement along the peripheral rim of the mass.

* **T2w (`BraTSPED_00088_T2w_axial_collage.png`, `BraTSPED_00088_T2w_coronal_collage.png`, `BraTSPED_00088_T2w_sagittal_collage.png`, `BraTSPED_00088_T2w_multiplanar_3x3.png`):**
 * The lesion is markedly T2 hyperintense with internal heterogeneous signal structure and a central fluid-bright cavity.
 * Severe mass effect is visible, with compression and partial obliteration of the right lateral ventricle body/atrium and third ventricle.

* **T2-FLAIR (`BraTSPED_00088_T2f_axial_collage.png`, `BraTSPED_00088_T2f_coronal_collage.png`, `BraTSPED_00088_T2f_sagittal_collage.png`, `BraTSPED_00088_T2f_multiplanar_3x3.png`):**
 * The expansile lesion shows hyperintense FLAIR signal.
 * Peritumoral vasogenic edema extending beyond the main tumor mass into surrounding cerebral white matter is minimal or absent.
 * Mild periventricular hyperintensity is noted along the ependymal lining of the dilated left lateral ventricle.

---

## 3. Lesion location, morphology, and apparent extent

* **Primary Epicenter and Laterality:** Centered in the right deep nuclear structures, predominantly involving the right thalamus, internal capsule, and right caudate nucleus (confirmed by burned-in MRI markers R/L and authoritative location metadata: centroid offset +15.43 mm right).
* **Morphology:** Large, well-delineated, rounded solid-cystic/necrotic expansile mass.
* **Apparent Extent:**
 * Superiorly and medially: Protrudes into the right lateral ventricle and third ventricle.
 * Inferiorly: Extends towards the right midbrain / brainstem cerebral peduncle.
 * Laterally: Abuts and displaces adjacent right hemispheric deep cerebral white matter.

---

## 4. Signal and enhancement characteristics

* **Signal Profile:** T1 hypointense, T2 and FLAIR hyperintense mass with internal heterogeneity.
* **Enhancement Pattern:** Contrast enhancement is **present**, displaying a thick, irregular peripheral/rim enhancement pattern surrounding a non-enhancing central cavity on T1c relative to T1n (`BraTSPED_00088_T1c_axial_collage.png`).

---

## 5. Cystic/necrotic/solid components

* **Cystic or Necrotic Component:** **Present**. The central core of the mass contains a well-defined non-enhancing central cavity with T1 hypointensity and T2 hyperintensity, consistent with central necrosis or cystic degeneration.
* **Solid Component:** **Present**, corresponding to the thick, peripherally enhancing soft-tissue wall surrounding the central necrotic cavity.

---

## 6. Edema and mass effect

* **Edema:** Peritumoral vasogenic edema outside the expansile tumor wall is **absent** or minimal on T2-FLAIR (ED volume = 0.000 mL).
* **Mass Effect:** **Present**. Significant compression of the adjacent right basal ganglia, thalamus, right lateral ventricle, third ventricle, and right midbrain.
* **Required Separate Ventricular Statements:**
 1. *Local ventricular compression/effacement:* **Present**, with compression and effacement of the right lateral ventricle (frontal horn, body, atrium) and third ventricle (`BraTSPED_00088_T2w_axial_collage.png`).
 2. *CSF-pathway obstruction:* **Present**, at the level of the third ventricle and right deep nuclear region.
 3. *Ventricular dilatation:* **Present**, with moderate enlargement of the contralateral left lateral ventricle and left temporal horn.
 4. *Transependymal T2/FLAIR signal:* **Present**, appearing as subtle hyperintensity around the dilated left lateral ventricle.
* **Hydrocephalus:** **Present**, characterized by obstructive supratentorial ventriculomegaly involving the contralateral left lateral ventricle secondary to mass effect and third-ventricle displacement.
* **Hemorrhage Statement:** Macroscopic blood products are **absent on T1n–T1c**. Microhemorrhage is not assessable on the supplied images due to the absence of SWI/T2* gradient echo sequences.

---

## 7. Midline shift effect

* **Midline Shift:** **Present**, showing leftward displacement of the septum pellucidum and third ventricle across the midline (`BraTSPED_00088_T1c_axial_collage.png`).

---

## 8. Segmentation overlay observations

*(Model-predicted computer labels; not pathology)*

* **ET (Enhancing Tumor, 6.440 mL):** Accurately outlines the thick, irregular rim enhancement observed on T1c (`BraTSPED_00088_ET_T1c_axial_overlay.png`).
* **NET (Non-Enhancing Tumor, 52.988 mL):** Covers the non-enhancing expansile solid mass and central cavity (`BraTSPED_00088_NET_T1n_axial_overlay.png`).
* **CC (Central Cavity / Cyst, 4.075 mL):** Selectively delineates the central necrotic core cavity on T1c (`BraTSPED_00088_CC_T1c_axial_overlay.png`).
* **ED (Peritumoral Edema, 0.000 mL):** Correctly marked absent, corroborating visual inspection of FLAIR images.
* **WT / TC (Whole Tumor / Tumor Core, 63.503 mL):** Encompasses the entire right deep nuclear mass lesion (`BraTSPED_00088_WT_T1c_axial_overlay.png`).

---

## 9. Anatomical visualization observations

*(Spatial overlap context from automated atlas; does not prove tissue invasion)*

* According to `BraTSPED_00088_combined_tumor_anatomy.png`, the whole tumor segmentation (63.503 mL) demonstrates spatial overlap with:
 * Right lateral ventricle: 24.385 mL (38.4% of tumor volume)
 * Right cerebral white matter: 11.909 mL (18.8% of tumor volume)
 * Right thalamus: 11.449 mL (18.0% of tumor volume; 96.7% of anatomical region occupied)
 * Right caudate: 5.485 mL (8.6% of tumor volume)
 * Brain-stem: 4.548 mL (7.2% of tumor volume)

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Synthesis:** The imaging features demonstrate a large, well-marginated, thick rim-enhancing expansile mass centered in the right deep nuclear structures (thalamus, internal capsule, caudate) with central necrosis, marked mass effect, leftward midline shift, and obstructive enlargement of the contralateral left lateral ventricle, without extensive peritumoral vasogenic edema.
* **Provisional Imaging Pattern (Radiologic impression, not histopathologic diagnosis):**
 * High-grade thalamic / deep nuclear glioma pattern or high-grade neuroepithelial tumor pattern (e.g., high-grade glioma / diffuse midline tumor spectrum).
 * Differential considerations include deep nuclear / thalamic high-grade glioma, high-grade neuroepithelial lesion, or necrotic low-grade tumor variant. Definitive diagnosis requires tissue histopathology and molecular analysis.

---

## 11. Image quality, uncertainty, and limitations

* **Quality:** All supplied multiplanar T1n, T1c, T2w, and T2-FLAIR sequences are of diagnostic visual quality.
* **Limitations:**
 * Diffusion-weighted imaging (DWI) is absent; cellularity and restricted diffusion cannot be evaluated.
 * SWI/T2* gradient echo sequence is absent; microhemorrhage and calcification cannot be fully assessed.

---

## 12. Items requiring radiologist verification

1. Confirmation of primary epicenter laterality (patient right thalamus/capsular region).
2. Assessment of midbrain/brainstem involvement versus severe compression/displacement.
3. Verification of obstructive hydrocephalus severity and leftward midline shift for neurosurgical management planning.

---

## 13. Reference-report comparison

* No radiologist-authored reference report was supplied with this case input.