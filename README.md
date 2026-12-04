# CAD vs Real Image Comparison

Python/OpenCV + Streamlit prototype for the VizExperts AI Developer Intern assignment.

## Dataset inputs
- `BG_00.png`: physical photograph
- `FG_00.png`: CAD rendering
- `Mask_00_00.bmp`: per-part stencil mask
- `0000.json`: part names and stencil values

## Run locally
```bash
pip install -r requirements.txt
streamlit run app/main.py
```

The supplied BMP stores stencil values in the red channel (OpenCV BGR index 2). The TestCase2 sample uses a manually estimated four-corner calibration if feature registration fails. Review overlays before interpreting results; this is a prototype, not a validated industrial inspection system. Ten of the 32 JSON stencil values have no pixels in the supplied mask. See `outputs/mask_label_audit.csv` and `architecture/problem_statement_2.md`.

## Sample observation
In the supplied photograph, the two upper front fastener positions appear as open holes, while the two lower front positions have visible fasteners. This is a visual observation for this view, not a trained automated classification.
