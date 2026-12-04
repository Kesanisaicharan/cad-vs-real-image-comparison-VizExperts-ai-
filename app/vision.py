import cv2
import numpy as np

def mask_labels(mask):
    """Read stencil IDs from the red channel of the supplied BMP."""
    return mask[:, :, 2] if mask.ndim == 3 else mask

def component_stats(label_img, value):
    binary = (label_img == int(value)).astype(np.uint8)
    area = int(binary.sum())
    if not area:
        return None
    ys, xs = np.where(binary)
    return {"area": area, "bbox": (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1),
            "centroid": (float(xs.mean()), float(ys.mean())), "mask": binary}

def largest_component_bbox(label_img, value):
    binary = (label_img == int(value)).astype(np.uint8)
    count, _, stats, _ = cv2.connectedComponentsWithStats(binary, 8)
    if count <= 1:
        return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    x, y, w, h, area = stats[i]
    return int(x), int(y), int(w), int(h), int(area)

def inspect_front_fastener(real_bgr, label_img, stencil_value, texture_threshold=20.0):
    """TestCase2-only heuristic: metal bolt heads have higher local texture than empty holes."""
    bbox = largest_component_bbox(label_img, stencil_value)
    if bbox is None:
        return {"status": "Not in mask", "texture_std": None, "bbox": None}
    x, y, w, h, _ = bbox
    crop = real_bgr[y:y+h, x:x+w]
    if crop.size == 0:
        return {"status": "Needs review", "texture_std": None, "bbox": bbox}
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    mx, my = int(w * .15), int(h * .15)
    inner = gray[my:max(my+1, h-my), mx:max(mx+1, w-mx)]
    score = float(inner.std())
    status = "Present (sample heuristic)" if score >= texture_threshold else "Absent (sample heuristic)"
    return {"status": status, "texture_std": score, "bbox": bbox}
