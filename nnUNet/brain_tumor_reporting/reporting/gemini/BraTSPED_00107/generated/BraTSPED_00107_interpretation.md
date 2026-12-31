# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following 10 images were supplied and reviewed for subject **BraTSPED_00107**:

1. `BraTSPED_00107_matched_axial_comparison_v3.png`: Original multi-sequence axial panel comparing T1n, T1c, T2w, and T2-FLAIR across matching axial levels.
2. `BraTSPED_00107_T1n_axial_collage.png`: Original non-contrast T1-weighted axial series.
3. `BraTSPED_00107_T1c_axial_collage.png`: Original post-contrast T1-weighted axial series.
4. `BraTSPED_00107_T2f_axial_collage.png`: Original T2-FLAIR axial series.
5. `BraTSPED_00107_T1c_multiplanar_3x3.png`: Original post-contrast T1-weighted multiplanar view (axial, coronal, sagittal).
6. `BraTSPED_00107_combined_tumor_anatomy.png`: Summary visualization showing orthogonal T1n views, model segmentation overlays, quantitative component volumes, and top SynthSeg anatomical overlap regions.
7. `BraTSPED_00107_WT_T1c_axial_overlay.png`: Model-predicted whole tumor (WT) segmentation overlay on axial T1c.
8. `BraTSPED_00107_ET_T1c_axial_overlay.png`: Model-predicted enhancing tumor (ET) segmentation overlay on axial T1c.
9. `BraTSPED_00107_NET_T2f_axial_overlay.png`: Model-predicted non-enhancing tumor (NET) segmentation overlay on axial T2-FLAIR.
10. `BraTSPED_00107_ED_T1c_axial_overlay.png`: Model-predicted peritumoral edema (ED) segmentation overlay on axial T1c.

---

## 2. Original MRI observations by sequence

* **T1n (Non-contrast T1-weighted)** (`BraTSPED_00107_T1n_axial_collage.png`, `BraTSPED_00107_matched_axial_comparison_v3.png`): Demonstrates massive expansile enlargement of the brainstem, centered primarily in the pons. The lesion is diffusely T1 hypointense to isointense relative to surrounding brain parenchyma. No hyperintense signal foci are observed to suggest macroscopic blood products.
* **T1c (Post-contrast T1-weighted)** (`BraTSPED_00107_T1c_axial_collage.png`, `BraTSPED_00107_T1c_multiplanar_3x3.png`): The vast majority of the expanded brainstem lesion is non-enhancing. Sparse, faint, punctate, and patchy foci of subtle enhancement are noted internally within the dorsal/central brainstem.
* **T2w (T2-weighted)** (`BraTSPED_00107_matched_axial_comparison_v3.png`): Shows diffuse, marked T2 hyperintensity expanding the brainstem, completely effacing the adjacent CSF cisterns and fourth ventricle.
* **T2f (T2-FLAIR)** (`BraTSPED_00107_T2f_axial_collage.png`): Confirms expansive, diffusely hyperintense T2-FLAIR abnormality throughout the pons, midbrain, medulla, and bilateral middle cerebellar peduncles, extending rostrally into the diencephalon/ventral DC.

---

## 3. Lesion location, morphology, and apparent extent

* **Primary site**: Centered in the midline brainstem, demonstrating marked, diffuse pontine expansion.
* **Involved brainstem subregions**:
  * **Pons**: Diffusely enlarged and bulbous, causing flattening against the clivus and partial engulfment/displacement of the basilar artery ventrally.
  * **Midbrain**: Involved superiorly by direct rostral extension.
  * **Medulla**: Involved inferiorly by caudal extension.
* **Posterior fossa and cerebellar extension**:
  * **Cerebellar peduncles**: Bilateral middle cerebellar peduncles are infiltrated and expanded by hyperintense tumor tissue.
  * **Cerebellar hemispheres & Vermis**: Direct involvement of the anterior vermis and adjacent bilateral cerebellar cortex/white matter.
* **Supratentorial extension**: Extends superiorly through the cerebral peduncles into the thalamic/diencephalic region (ventral DC).

---

## 4. Signal and enhancement characteristics

* **Signal characteristics**: Diffusely T1 hypointense and markedly T2/FLAIR hyperintense.
* **Enhancement pattern**: Faint, patchy, punctate internal enhancement is **present**, though the mass is predominantly non-enhancing.
* **Hemorrhage**: Macroscopic blood products are **absent on T1n–T1c comparison**. (Susceptibility-weighted or gradient-echo imaging was not supplied; microhemorrhage is not assessable).

---

## 5. Cystic/necrotic/solid components

* **Cyst or necrosis**: **Absent**. The lesion is a solid, diffusely infiltrative, expansile mass without well-defined fluid-filled cysts or central necrotic cavities with surrounding rim enhancement (structured CC volume = 0.000 mL).

---

## 6. Edema and mass effect

* **Edema**: Peritumoral vasogenic edema is **absent** (or minimal/not clearly separable from the expansile, infiltrating tumor itself; structured ED volume = 0.001 mL).
* **Mass effect**: **Present** and marked. Expansile enlargement of the brainstem causes severe compression and effacement of the fourth ventricle, aqueduct of Sylvius, prepontine cistern, and perimesencephalic cisterns.
* **Hydrocephalus**: **Present**. Severe obstructive hydrocephalus is visible, characterized by marked dilatation of the temporal horns and body of both lateral ventricles secondary to compression of the aqueduct and fourth ventricle.
* **Ventricular details**:
  * *Local ventricular effacement*: Severe compression/effacement of the fourth ventricle and cerebral aqueduct.
  * *CSF pathway obstruction*: Complete effacement of the aqueduct and fourth ventricle.
  * *Ventricular dilatation*: Marked supratentorial lateral ventriculomegaly with prominent temporal horn enlargement.
  * *Transependymal signal*: Mild periventricular T2/FLAIR hyperintensity surrounding the dilated lateral ventricles, consistent with transependymal CSF migration.

---

## 7. Midline shift effect

* **Midline shift**: **Absent**. The lesion is midline-centered and symmetric/expansile without significant lateral displacement of the septum pellucidum or third ventricle.

---

## 8. Segmentation overlay observations

* `BraTSPED_00107_WT_T1c_axial_overlay.png` and `BraTSPED_00107_NET_T2f_axial_overlay.png`: Show comprehensive coverage of the expansile brainstem mass by the whole tumor (WT) and non-enhancing tumor (NET) masks (WT volume = 84.485 mL; NET volume = 82.113 mL).
* `BraTSPED_00107_ET_T1c_axial_overlay.png`: Captures small scattered punctate enhancement foci within the brainstem (ET volume = 2.371 mL).
* `BraTSPED_00107_ED_T1c_axial_overlay.png`: Reflects a single isolated voxel (ED volume = 0.001 mL), corroborating the absence of a distinct vasogenic edema halo.

---

## 9. Anatomical visualization observations

* `BraTSPED_00107_combined_tumor_anatomy.png`: Top atlas spatial overlap regions for the whole tumor volume include:
  * CSF: 15.772 mL (18.67% of tumor)
  * Brain-stem: 7.926 mL (9.38% of tumor; 77.44% of brain-stem anatomy occupied)
  * Left cerebellum cortex: 5.381 mL (6.37% of tumor)
  * Right cerebellum cortex: 4.846 mL (5.74% of tumor)
  * Right ventral DC: 2.710 mL (3.21% of tumor)

*Note: Spatial overlap demonstrates anatomical alignment and mass effect, not proof of invasion.*

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Synthesis**: Diffusely infiltrating, massively expansile midline brainstem mass centered in the pons with midbrain, medullary, cerebellar peduncle, and diencephalic extension. The mass is non-enhancing for the vast majority of its extent with only sparse punctate enhancement, lacks necrosis or separable vasogenic edema, and causes severe mass effect resulting in obstructive hydrocephalus.
* **Provisional imaging pattern**: **Diffuse midline glioma / diffuse intrinsic pontine glioma (DIPG) pattern** (radiologic impression, not histopathologic diagnosis).

---

## 11. Image quality, uncertainty, and limitations

* Image quality is adequate across T1n, T1c, T2, and T2-FLAIR sequences.
* Diffusion-weighted imaging (DWI) and susceptibility-weighted imaging (SWI/T2*) were not provided; cellularity/diffusion restriction and microhemorrhage cannot be assessed.
* Age and sex were not supplied.

---

## 12. Items requiring radiologist verification

* Verification of the precise craniocaudal and peduncular boundaries of tumor involvement.
* Confirmation of obstructive hydrocephalus severity and neurosurgical requirement for CSF diversion.
* Evaluation of basilar artery displacement and degree of encasement.

---

## 13. Reference-report comparison

* No radiologist reference report was supplied for comparison.