import numpy as np
from app.vision import mask_labels, component_stats, largest_component_bbox, inspect_front_fastener

def test_mask_labels_reads_red_channel():
    mask=np.zeros((2,2,3),dtype=np.uint8); mask[:,:,2]=[[1,2],[0,3]]
    assert mask_labels(mask).tolist()==[[1,2],[0,3]]

def test_component_stats_missing_label():
    assert component_stats(np.zeros((4,4),dtype=np.uint8),7) is None

def test_component_stats_existing_label():
    a=np.zeros((4,4),dtype=np.uint8); a[1:3,1:3]=5
    s=component_stats(a,5)
    assert s["area"]==4 and s["bbox"]==(1,1,3,3)

def test_largest_component_bbox_ignores_noise():
    a=np.zeros((20,20),dtype=np.uint8); a[5:10,5:10]=4; a[1,1]=4
    assert largest_component_bbox(a,4)==(5,5,5,5,25)

def test_sample_texture_heuristic():
    labels=np.zeros((40,40),dtype=np.uint8); labels[5:35,5:35]=8
    rng=np.random.default_rng(4)
    real=rng.integers(40,220,size=(40,40,3),dtype=np.uint8)
    assert inspect_front_fastener(real,labels,8)["status"].startswith("Present")
