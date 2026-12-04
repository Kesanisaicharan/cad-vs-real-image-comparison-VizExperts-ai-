# CAD vs Real Image Comparison — VizExperts AI Developer Intern

Python/OpenCV + Streamlit prototype for comparing a physical assembly photograph with a CAD rendering and per-part stencil mask.

## Visual results

### Physical assembly — sample fastener inspection
![Annotated comparison of the real assembly and detected front fasteners](docs/images/front_fastener_comparison.jpg)

### CAD part mask — colorized
![Colorized CAD part mask](docs/images/cad_mask_colorized.jpg)

### CAD part mask — stencil visualization
![CAD stencil labels visualization](docs/images/cad_mask_stencil_visualization.jpg)

## TestCase2 files
- `BG_00.png`: physical assembly photograph
- `FG_00.png`: CAD rendering
- `Mask_00_00.bmp`: per-part stencil mask
- `0000.json`: part names and stencil values

All images are 2902 × 2176. The JSON lists 32 parts; 22 stencil values have pixels in the mask and 10 have no pixels. A missing mask label is a mask/data consistency issue, **not proof that a physical part is absent**.

## Demonstrated result
The annotated sample checks four front M8 fastener locations:
- Upper-left and upper-right: absent (recessed holes; no fastener heads visible).
- Lower-left and lower-right: present (metallic fastener heads visible).

The app uses a simple local-texture heuristic for these four positions only. It is not a trained or industrially validated detector. Other parts remain unclassified and require review or a dedicated detector.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app/main.py
```
Upload the four TestCase2 files in the sidebar.

## Outputs
- `outputs/mask_label_audit.csv`: JSON-to-mask mapping audit
- `outputs/front_fastener_sample_results.csv`: four reviewed fastener sample results
- `outputs/screenshots/testcase2_front_fastener_status.png`: annotated real photograph
- `architecture/problem_statement_2.md`: high-level location/dimension inspection architecture

## Limitations
1. The current feature matcher did not produce enough reliable inliers. The supplied pair requires calibrated/manual registration before general component projection.
2. Texture-based presence scoring is sample-specific; lighting, camera, material, and viewpoint changes require calibration and validation.
3. One uncalibrated 2D photo cannot reliably establish true 3D dimensions. Use calibrated cameras and scale/depth information or multiple views.
4. Full 32-part automatic classification is not yet validated. Report uncertain cases as REVIEW, not absent.
