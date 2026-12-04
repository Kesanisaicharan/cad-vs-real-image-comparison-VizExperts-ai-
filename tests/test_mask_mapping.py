import json
from pathlib import Path
import cv2
from app.vision import mask_labels, component_stats


def test_mask_labels_reads_red_channel():
    import numpy as np
    mask = np.zeros((2, 2, 3), dtype=np.uint8)
    mask[:, :, 2] = [[1, 2], [0, 3]]
    assert mask_labels(mask).tolist() == [[1, 2], [0, 3]]


def test_component_stats_missing_label():
    import numpy as np
    assert component_stats(np.zeros((4, 4), dtype=np.uint8), 7) is None


def test_component_stats_existing_label():
    import numpy as np
    labels = np.zeros((4, 4), dtype=np.uint8)
    labels[1:3, 1:3] = 5
    stats = component_stats(labels, 5)
    assert stats['area'] == 4
    assert stats['bbox'] == (1, 1, 3, 3)
