# TestCase2 dataset inspection

- Image dimensions: 2902 × 2176 for real, CAD, and mask.
- JSON entries: 32.
- Distinct non-zero stencil values represented: 22.
- JSON stencil values with no pixels: 1, 3, 6, 10, 12, 13, 18, 20, 26, 27.
- Mask values are stored in OpenCV BGR channel index 2 (red channel).

The ten missing stencil values cannot be spatially projected from the supplied mask. This is a mask/data consistency issue and must not be interpreted as physical absence.

Visual review of four front M8 fastener locations: two upper fasteners absent (holes only) and two lower fasteners present (metallic heads visible). See `outputs/front_fastener_sample_results.csv` and the annotated screenshot. These are sample observations, not validated predictions for all 32 parts.
