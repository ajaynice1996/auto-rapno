# 04 — Final report section selection

After report synthesis, the generator copies only the checked sections into
`{subject_id}.md`.

The complete synthesized report remains in `{subject_id}_report.md`.
The Stage 1 interpretation remains in `{subject_id}_interpretation.md`.

Edit the checkboxes below. Use `[x]` to keep a section and `[ ]` to omit it
from the final `{subject_id}.md` file.

The heading titles must match the synthesized report. The numbers below set
the order and numbering of the final `{subject_id}.md` file.

## Selected sections

- [x] 1. Examination and available data
- [x] 2. Findings
- [x] 3. Impression
- [x] 4. Type
- [x] 5. Characterization
- [x] 6. Grade
- [x] 7. Tumor segmentation and quantitative measurements
- [x] 8. Anatomical distribution / spatial overlap
- [x] 9. Image, segmentation, and anatomical QC
- [x] 10. Limitations and data discrepancies
- [x] 11. Summary
- [x] 12. Review checklist
- [x] 13. Any other

## Notes

- Keep the heading titles unchanged so the generator can match sections.
- The report title, subject ID, and research-draft status are always kept.
- Unchecked sections stay in `{subject_id}_report.md` and are omitted only
  from `{subject_id}.md`.
- QC and Limitations are kept because they record mask concordance, tiny
  labels, missing sequences, and source discrepancies that the review
  checklist depends on.
