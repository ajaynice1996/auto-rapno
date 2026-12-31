# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following image files supplied for subject **BraTSPED_00095** were reviewed:

* **Original MRI without overlays (Primary Evidence):**
 * `BraTSPED_00095_T1n_axial_collage.png` (T1-weighted non-contrast axial views)
 * `BraTSPED_00095_T1n_coronal_collage.png` (T1-weighted non-contrast coronal views)
 * `BraTSPED_00095_T1n_sagittal_collage.png` (T1-weighted non-contrast sagittal views)
 * `BraTSPED_00095_T1n_multiplanar_3x3.png` (T1-weighted non-contrast multiplanar orthogonal views)
 * `BraTSPED_00095_T1c_axial_collage.png` (T1-weighted post-contrast axial views)
 * `BraTSPED_00095_T1c_coronal_collage.png` (T1-weighted post-contrast coronal views)
 * `BraTSPED_00095_T1c_sagittal_collage.png` (T1-weighted post-contrast sagittal views)
 * `BraTSPED_00095_T1c_multiplanar_3x3.png` (T1-weighted post-contrast multiplanar orthogonal views)
 * `BraTSPED_00095_T2w_axial_collage.png` (T2-weighted axial views)
 * `BraTSPED_00095_T2w_coronal_collage.png` (T2-weighted coronal views)
 * `BraTSPED_00095_T2w_sagittal_collage.png` (T2-weighted sagittal views)
 * `BraTSPED_00095_T2w_multiplanar_3x3.png` (T2-weighted multiplanar orthogonal views)
 * `BraTSPED_00095_T2f_axial_collage.png` (T2-FLAIR axial views)
 * `BraTSPED_00095_T2f_coronal_collage.png` (T2-FLAIR coronal views)
 * `BraTSPED_00095_T2f_sagittal_collage.png` (T2-FLAIR sagittal views)
 * `BraTSPED_00095_T2f_multiplanar_3x3.png` (T2-FLAIR multiplanar orthogonal views)
 * `BraTSPED_00095_matched_axial_comparison_v3.png` (Side-by-side coregistered axial comparison across T1n, T1c, T2f, T2w)

* **Model-Derived Tumor Segmentation Overlays:**
 * `BraTSPED_00095_ET_T1n_axial_overlay.png` & `BraTSPED_00095_ET_T1c_axial_overlay.png` & `BraTSPED_00095_ET_T2f_axial_overlay.png` & `BraTSPED_00095_ET_T2w_axial_overlay.png` & `BraTSPED_00095_ET_T1c_multiplanar_3x3_overlay.png` (Enhancing tumor mask overlays)
 * `BraTSPED_00095_NET_T1n_axial_overlay.png` & `BraTSPED_00095_NET_T1c_axial_overlay.png` & `BraTSPED_00095_NET_T2f_axial_overlay.png` & `BraTSPED_00095_NET_T2w_axial_overlay.png` & `BraTSPED_00095_NET_T1c_multiplanar_3x3_overlay.png` (Non-enhancing tumor core mask overlays)
 * `BraTSPED_00095_WT_T1n_axial_overlay.png` & `BraTSPED_00095_WT_T1c_axial_overlay.png` & `BraTSPED_00095_WT_T2f_axial_overlay.png` & `BraTSPED_00095_WT_T2w_axial_overlay.png` & `BraTSPED_00095_WT_T1c_multiplanar_3x3_overlay.png` (Whole tumor mask overlays)
 * `BraTSPED_00095_CC_T1c_axial_overlay.png` & `BraTSPED_00095_CC_T1c_multiplanar_3x3_overlay.png` (Cystic component mask overlays)

* **Anatomical & Overlap Visualizations:**
 * `BraTSPED_00095_combined_tumor_anatomy.png` (Multi-panel summary featuring component volumes, multiplanar views, overlays, and anatomical region overlap breakdown)

---

## 2. Original MRI observations by sequence

* **T1n (Native T1-weighted):**
 * Observed on `BraTSPED_00095_T1n_axial_collage.png`, `BraTSPED_00095_T1n_coronal_collage.png`, and `BraTSPED_00095_T1n_sagittal_collage.png`: A well-defined, somewhat lobulated intra-axial mass is located in the left periventricular deep white matter and thalamocapsular region, projecting into and expanding the body and atrium of the left lateral ventricle.
 * The lesion is predominantly T1-hypointense relative to surrounding deep gray matter and cerebral cortex.
 * No intrinsic high T1 signal intensity (T1 hyperintensity) is visible within the lesion to suggest acute or subacute macroscopic blood products.

* **T1c (Post-contrast T1-weighted):**
 * Observed on `BraTSPED_00095_T1c_axial_collage.png`, `BraTSPED_00095_T1c_coronal_collage.png`, and `BraTSPED_00095_T1c_multiplanar_3x3.png`: Comparison with T1n reveals focal, heterogeneous nodular contrast enhancement along the posterior/inferomedial aspect of the lesion.
 * The bulk of the periventricular/intraventricular mass shows non-enhancement or faint internal patchy hypo-enhancement rather than rim or peripheral annular enhancement.

* **T2w (T2-weighted):**
 * Observed on `BraTSPED_00095_T2w_axial_collage.png`, `BraTSPED_00095_T2w_coronal_collage.png`, and `BraTSPED_00095_T2w_multiplanar_3x3.png`: The lesion exhibits crisp, hyperintense T2 signal relative to the normal brain parenchyma, with slight internal signal heterogeneity.
 * Margins against the adjacent left lateral ventricle and surrounding deep white matter are largely distinct.

* **T2f (T2-FLAIR):**
 * Observed on `BraTSPED_00095_T2f_axial_collage.png`, `BraTSPED_00095_T2f_coronal_collage.png`, and `BraTSPED_00095_T2f_multiplanar_3x3.png`: The mass demonstrates bright T2-FLAIR hyperintensity.
 * There is no prominent, finger-like peritumoral vasogenic edema extending into the surrounding lobar white matter beyond the visible expanded tumor bulk.

---

## 3. Lesion location, morphology, and apparent extent

* **Primary site & laterality:** Centered in the left periventricular deep cerebral white matter and adjacent left thalamocapsular region, extending directly into the body and atrium of the left lateral ventricle.
* **Laterality confirmation:** Standard anatomical markers confirm the primary epicenter is strictly left-sided (centroid offset -11.3 mm, left cerebral white matter and left lateral ventricle dominant).
* **Morphology & extent:** The mass is a rounded, slightly lobulated solid-appearing intra-axial lesion that projects exophytically into the left lateral ventricle. It abuts the left thalamus inferomedially and extends superiorly into the corona radiata / deep centrum semiovale, without brainstem involvement.

---

## 4. Signal and enhancement characteristics

* **Signal Intensity:** Intrinsic T1 hypointensity on T1n and T2/FLAIR hyperintensity on T2w/T2-FLAIR.
* **Enhancement Pattern:** Direct side-by-side comparison of `BraTSPED_00095_T1n_axial_collage.png` and `BraTSPED_00095_T1c_axial_collage.png` demonstrates focal nodular contrast enhancement confined to a discrete segment of the lesion, while the remainder of the lesion mass remains non-enhancing.

---

## 5. Cystic/necrotic/solid components

* **Solid component:** The lesion is overwhelmingly solid in character based on T1n, T2w, and T1c signal properties.
* **Cystic/necrotic component:** No fluid-fluid levels, large smooth fluid cysts, or necrotic cores with peripheral rim enhancement are visible on the original sequences. Minute internal microcystic or non-enhancing cavitary foci are minor features.

---

## 6. Edema and mass effect

* **Local Ventricular Compression/Effacement:** Present. Observed on `BraTSPED_00095_T1n_axial_collage.png` and `BraTSPED_00095_T2w_axial_collage.png`, the mass compresses and expands the atrium and body of the left lateral ventricle.
* **CSF Pathway Obstruction:** Absent. The aqueduct of Sylvius and fourth ventricle remain patent.
* **Temporal Horn or Lateral Ventricle Dilatation:** Absent. There is no upstream entrapped temporal horn enlargement or generalized ventriculomegaly.
* **Transependymal T2/FLAIR Signal:** Absent. No periventricular CSF transudation signal is observed on `BraTSPED_00095_T2f_axial_collage.png`.
* **Hydrocephalus:** Absent. Although local compression of the left lateral ventricle is present, true hydrocephalus (ventricular dilatation with upstream enlargement or obstructed CSF flow) is absent.
* **Peritumoral Edema:** Absent (or minimal). Signal abnormality on `BraTSPED_00095_T2f_axial_collage.png` is confined to the expansive mass without significant surrounding white matter vasogenic edema.

---

## 7. Midline shift effect

* **Midline Shift:** Absent. Observed on `BraTSPED_00095_T1n_axial_collage.png` and `BraTSPED_00095_T2w_coronal_collage.png`, the septum pellucidum and third ventricle remain positioned close to the midline without significant lateral displacement toward the right.

---

## 8. Segmentation overlay observations

* **Enhancing Tumor (ET) Overlay:**
 * Observed on `BraTSPED_00095_ET_T1c_axial_overlay.png` and `BraTSPED_00095_ET_T1c_multiplanar_3x3_overlay.png`: Model-predicted ET mask (0.289 mL) correctly maps onto the focal region of contrast enhancement along the posterior/inferomedial margin of the mass.
* **Non-Enhancing Tumor (NET) Overlay:**
 * Observed on `BraTSPED_00095_NET_T1n_axial_overlay.png` and `BraTSPED_00095_NET_T1c_multiplanar_3x3_overlay.png`: Model-predicted NET mask (16.943 mL) encompasses the primary expansive T1-hypointense, T2-hyperintense solid mass.
* **Whole Tumor (WT) Overlay:**
 * Observed on `BraTSPED_00095_WT_T2f_axial_overlay.png`: The WT mask (17.440 mL) captures the full volume of the lesion without extending significantly into normal surrounding tissue, corroborating the absence of extensive peritumoral edema.
* **Cystic Component (CC) Overlay:**
 * Observed on `BraTSPED_00095_CC_T1c_axial_overlay.png`: Small CC mask (0.208 mL) represents tiny focal non-enhancing internal cavities within the lesion core.

---

## 9. Anatomical visualization observations

* Observed on `BraTSPED_00095_combined_tumor_anatomy.png`:
 * Quantitative whole tumor overlap is heavily concentrated in the left cerebral white matter (8.654 mL; 49.62% of tumor) and the left lateral ventricle (7.108 mL; 40.76% of tumor), with minor overlap in the right cerebral white matter (0.619 mL; 3.55%), left thalamus (0.243 mL; 1.39%), and extra-ventricular CSF (0.236 mL; 1.35%).
 * *Note:* Anatomical spatial overlap indicates computational intersection post-registration and does not constitute histopathological invasion or tissue destruction.

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Required Feature Summary:**
 * **Enhancement:** Present (focal, nodular enhancement on T1c).
 * **Cyst or necrosis:** Absent (predominantly solid mass; no overt fluid cyst or necrotic cavity).
 * **Edema:** Absent (no vasogenic peritumoral T2-FLAIR signal extension).
 * **Mass effect:** Present (local left lateral ventricle compression).
 * **Hydrocephalus:** Absent.
 * **Hemorrhage:** Macroscopic blood products are absent on T1n–T1c comparison; microhemorrhage is not assessable on the supplied images due to missing SWI/T2* sequences.
 * **Midline shift:** Absent.

* **Synthesis & Provisional Imaging Pattern:**
 * The overall radiological phenotype is a well-circumscribed, predominantly solid, non-edematous left periventricular/thalamocapsular mass with focal nodular enhancement projecting into the left lateral ventricle.
 * A circumscribed solid deep cerebral white matter / intraventricular-periventricular mass with limited focal enhancement and minimal edema favors a low-grade neuroepithelial lesion differential (such as pilocytic astrocytoma, ganglioglioma, or low-grade glioma pattern).

---

## 11. Image quality, uncertainty, and limitations

* **Image Quality:** Multiplanar standard MRI sequences (T1n, T1c, T2w, T2f) are clear and well-aligned.
* **Technical Limitations:** Advanced diagnostic sequences including Susceptibility-Weighted Imaging (SWI/T2*), Diffusion-Weighted Imaging (DWI/ADC), Magnetic Resonance Spectroscopy (MRS), and MR Perfusion are not supplied in this dataset.
* **Diagnostic Uncertainty:** Absence of SWI limits assessment for microhemorrhage or calcification. Absence of DWI limits assessment for cellularity/restricted diffusion.

---

## 12. Items requiring radiologist verification

1. Verification of focal nodular enhancement localization relative to choroid plexus vs intrinsic tumor wall on T1c.
2. Confirmation of left thalamocapsular vs pure subependymal origin.
3. Confirmation of complete absence of peritumoral edema on T2-FLAIR.
4. Confirmation that microhemorrhage and calcification remain unassessed due to missing SWI/T2* images.