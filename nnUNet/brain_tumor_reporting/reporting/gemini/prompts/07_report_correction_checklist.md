# Report correction checklist from the report review

These corrections come from comparing generated reports with
radiologist reports, including the original 15-case review and
the later reports through BraTSPED_00199. They are reporting
rules, not case-specific diagnoses. Do not copy a radiologist
report.

Correct only what the supplied images and case summary
support. If a feature cannot be assessed, write
"not assessable on the supplied images."

## Findings
- Open with one radiology-style paragraph: primary site,
  laterality, and principal imaging features.
- State enhancement, cyst or necrosis, edema, mass effect,
  hydrocephalus, hemorrhage, and midline shift as present,
  absent, or not assessable.
- Compare T1n with T1c before calling enhancement or
  hemorrhage. Include one hemorrhage sentence.
- Treat subtle, faint, punctate, patchy, and septal
  enhancement as present.
- Decide edema from T2/FLAIR, not from ED volume.
- Decide cyst or necrosis from MRI appearance, not from CC
  volume. Call cyst or necrosis present when T2/FLAIR shows
  a cavity, even if CC volume is 0.0 mL.
- Assess macroscopic hemorrhage on T1n, T1c, T2w, and
  T2-FLAIR even when SWI is missing.
- Separate intrinsic tumor T2/FLAIR signal from surrounding
  edema. Several drafts omitted mild edema or treated the
  whole T2-bright mass as edema.
- State local ventricular compression, CSF-pathway
  obstruction, temporal-horn or lateral-ventricle dilatation,
  and transependymal signal separately.
- Call hydrocephalus present only when upstream ventricular
  dilatation is visible. Compression or fourth-ventricle
  effacement alone is mass effect.
- Do not cite ET, CC, or ED volumes as proof of an imaging
  finding.
- Do not cite slice index ranges.
- Do not write a laterality-discrepancy note. Keep laterality
  from the MRI markers and put review items in the checklist.

## Location and laterality
- Lock location to the original MRI and the top overlap
  regions. Use MRI markers first. Use the centroid only as
  support.
- Separate epicenter from extent. Name the structure that
  contains the bulk of the mass first, then the additional
  involved structures.
- The opening Findings paragraph must name the same side as
  the MRI markers and the location block.
- If the mass crosses the midline, write midline-centered
  with left or right extension.
- For posterior-fossa masses, name pons, midbrain, medulla,
  vermis, cerebellar hemisphere, and cerebellar peduncle
  separately when each is involved. Do not default a
  brainstem mass to pons.
- If top overlap is brainstem or cerebellum, keep an
  intra-axial posterior-fossa epicenter. Do not call the mass
  extra-axial or CPA unless a CSF cleft is visible.
- If tumor core is thalamic or capsular, keep that deep site.
  Do not relocate the mass to a lobe involved only by edema
  or atlas overlap.
- Recheck peduncle and cerebellar extension. One pontine
  draft used centroid right while cerebellar extension needed
  review. Another posterior-fossa draft omitted vermis.

## Impression
- Keep a short numbered synthesis of the image-supported
  findings.
- Include a provisional pattern or differential only when
  supported. Otherwise write that the pattern is
  indeterminate.
- Do not claim definitive pathology, WHO grade, or
  molecular subtype.
- Do not recommend treatment, surgery, or urgent clinical
  management.

## Type
- Do not leave Type as a location restatement only.
- Add the imaging pattern and a short site-based differential
  when the images support it.
- Age is not supplied unless the case summary gives a verified age.
  Do not call the MRI, patient, or lesion pediatric or paediatric.
- Use the supplied tumor-pattern tables. Match
  imaging pattern and location. Do not copy a table
  diagnosis name, WHO grade, or molecular subtype.
- Keep the label "radiologic impression, not histopathologic
  diagnosis."
- Pontine Type may use a diffuse intrinsic / diffuse midline
  pattern only when diffuse pontine enlargement is visible.
  A circumscribed or dorsal enhancing brainstem mass should
  stay a low-grade differential.
- Hypothalamic, chiasmatic, or third-ventricular Type should
  include a low-grade midline differential when enhancement
  is intense. Do not convert that enhancement into a
  high-grade type.

## Characterization
- Summarize location, margins, solid/cystic/necrotic
  appearance, signal, enhancement, edema, and mass effect.
- Do not repeat the whole Findings section.
- Keep Characterization consistent with Findings. If Findings
  say a necrotic core or mild edema is present, Characterization
  must not omit it.

## Grade
- Keep grade unestimated unless necrosis, marked edema, and
  aggressive margins are all visible.
- Enhancement alone is not high-grade. Pilocytic astrocytoma
  and other low-grade tumors can enhance intensely.
- Do not call an intensely enhancing midline, hypothalamic,
  or third-ventricular mass higher-grade from enhancement,
  hydrocephalus, or mass effect.
- Do not assign a numeric WHO grade.
- If a directional estimate is given, label it provisional and
  state that WHO CNS grade requires histopathology and
  molecular confirmation.

## Sections that must stay evidence-based
- Examination lists only supplied sequences.
- Quantitative measurements copy the case summary exactly.
- In the quantitative table, write TC as TC (ET + NET + CC)
  and WT as WT (ET + NET + CC + ED).
- Do not write that volumes are model-derived.
- Do not write that TC and WT are composite totals.
- Section 7 includes the whole-tumor L x W x D from
  `whole_tumor_dimensions` when that measurement is supplied.
- Anatomical overlap is spatial correspondence, not invasion.
- Review checklist names the items that still need human
  confirmation, especially enhancement, edema, hemorrhage,
  hydrocephalus, laterality, and posterior-fossa extent.

## Priority corrections seen in the reviewed reports
- Missing feature statements, especially hydrocephalus,
  hemorrhage, cyst or necrosis, and edema.
- Hydrocephalus called from compression, or omitted when
  upstream dilatation was visible.
- Subtle, punctate, or septal enhancement called absent.
- Cyst or necrosis denied because CC volume was 0.0 mL.
- Hemorrhage omitted, denied without a T1n-T1c sentence, or
  called unassessable only because SWI was missing.
- Edema omitted or decided from volume.
- Location epicenter mixed with extent, or moved away from
  the MRI and top overlap regions.
- Extra-axial or CPA wording for an intra-axial posterior
  fossa mass.
- Type left as site only, or converted into a named diagnosis.
- Higher-grade wording on an enhancing midline mass.
- Posterior-fossa extent incomplete.
- Slice numbers or laterality-discrepancy notes left in the
  named report.
