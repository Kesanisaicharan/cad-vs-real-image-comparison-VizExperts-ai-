import json
import cv2
import numpy as np
import pandas as pd
import streamlit as st
from app.vision import mask_labels, inspect_front_fastener

st.set_page_config(page_title="CAD vs Real Inspection", layout="wide")
st.title("CAD vs Real Image Comparison")
st.caption("TestCase2 prototype — mask-guided visual inspection.")

def decode(upload, flag=cv2.IMREAD_UNCHANGED):
    image = cv2.imdecode(np.frombuffer(upload.getvalue(), np.uint8), flag)
    if image is None:
        raise ValueError(f"Could not decode {upload.name}")
    return image

def read_parts(raw):
    obj = json.loads(raw)
    if not isinstance(obj, dict) or not obj:
        raise ValueError("Expected JSON mapping mask filename to part entries.")
    return next(iter(obj.values()))

st.sidebar.header("Input files")
real_f = st.sidebar.file_uploader("Real photograph (BG_00.png)", type=["png","jpg","jpeg"])
cad_f = st.sidebar.file_uploader("CAD rendering (FG_00.png)", type=["png","jpg","jpeg"])
mask_f = st.sidebar.file_uploader("Part mask (BMP/PNG)", type=["bmp","png"])
json_f = st.sidebar.file_uploader("Part mapping JSON", type=["json"])

if all([real_f, cad_f, mask_f, json_f]):
    try:
        real = decode(real_f, cv2.IMREAD_COLOR)
        cad = decode(cad_f, cv2.IMREAD_COLOR)
        mask = decode(mask_f, cv2.IMREAD_UNCHANGED)
        parts = read_parts(json_f.getvalue().decode("utf-8-sig"))
        labels = mask_labels(mask)
        if labels.shape[:2] != cad.shape[:2]:
            st.error("CAD image and mask dimensions differ.")
            st.stop()
        if real.shape[:2] != cad.shape[:2]:
            st.error("This sample mode requires equal-sized images and calibrated alignment.")
            st.stop()

        st.subheader("JSON-to-mask audit")
        rows = []
        for part in parts:
            v = int(part["StencilValue"])
            n = int(np.count_nonzero(labels == v))
            rows.append({"Part": part["Name"], "Stencil": v, "Mask pixels": n,
                         "Mapping": "Available" if n else "Missing from mask"})
        audit = pd.DataFrame(rows)
        st.dataframe(audit, use_container_width=True, hide_index=True)
        st.download_button("Download mask audit CSV", audit.to_csv(index=False), "mask_audit.csv", "text/csv")

        st.subheader("Four front M8 fastener sample")
        st.warning("Sample-specific texture heuristic only. Do not interpret results for other parts as automated classifications.")
        targets = {30:"Upper-left front fastener", 31:"Upper-right front fastener",
                   28:"Lower-left front fastener", 29:"Lower-right front fastener"}
        results, annotated = [], real.copy()
        for value, name in targets.items():
            r = inspect_front_fastener(real, labels, value)
            results.append({"Part":name, "Stencil":value, "Status":r["status"],
                            "Texture std":round(r["texture_std"],2) if r["texture_std"] is not None else None})
            if r["bbox"]:
                x,y,w,h,_ = r["bbox"]
                color = (0,200,0) if r["status"].startswith("Present") else (0,0,255)
                cv2.rectangle(annotated,(x,y),(x+w,y+h),color,5)
                cv2.putText(annotated,r["status"].split(" (")[0],(x,max(35,y-12)),
                            cv2.FONT_HERSHEY_SIMPLEX,.9,color,2,cv2.LINE_AA)
        result = pd.DataFrame(results)
        st.dataframe(result, use_container_width=True, hide_index=True)
        st.download_button("Download fastener results CSV", result.to_csv(index=False),
                           "front_fastener_results.csv", "text/csv")
        c1,c2 = st.columns(2)
        with c1: st.image(cv2.cvtColor(cad,cv2.COLOR_BGR2RGB),caption="CAD reference",use_container_width=True)
        with c2: st.image(cv2.cvtColor(annotated,cv2.COLOR_BGR2RGB),caption="Real: green present, red absent",use_container_width=True)
        st.info("A stencil value missing from the mask is a data issue, not proof of physical absence. Other components require a dedicated detector or human review.")
    except Exception as exc:
        st.exception(exc)
else:
    st.write("Upload the four TestCase2 files using the sidebar.")
