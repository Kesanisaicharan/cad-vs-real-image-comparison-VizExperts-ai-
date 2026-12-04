# Problem Statement 2 — High-level architecture

1. Acquire calibrated images of the physical assembly under controlled lighting and a fixed camera pose.
2. Load CAD geometry and per-part segmentation/instance masks with part IDs and nominal dimensions.
3. Register the real image to the CAD view using fiducials or stable geometric features; estimate a homography for planar views or camera-calibrated PnP/3D registration for non-planar assemblies.
4. Detect/segment each physical component and associate detections with CAD part IDs.
5. Compare presence, 2D position, orientation, projected dimensions, and (where calibrated 3D/depth is available) true dimensions against tolerances.
6. Produce a traceable report with PASS / FAIL / REVIEW, confidence, measured deviations, annotated images, and audit metadata.

**Important constraints:** A single uncalibrated photograph cannot establish true physical dimensions reliably. Use camera calibration, known scale/reference geometry, controlled pose, and ideally depth/stereo or multiple views for 3D dimensions. Homography is appropriate only for approximately planar views.

**Validation:** Build labelled present/absent and location/dimension ground truth; report precision, recall, false-absence rate, localization error, and dimension error. Route low-confidence cases to human review.
