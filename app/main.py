import json
import cv2
import numpy as np
import pandas as pd
import streamlit as st
from app.vision import mask_labels, inspect_front_fastener

st.set_page_config(page_title="CAD vs Real Inspection",layout="wide")
st.title("CAD vs Real Image Comparison")
st.caption("TestCase2 prototype — mask-guided visual inspection.")

def decode(upload,flag=cv2.IMREAD_UNCHANGED):
    image=cv2.imdecode(np.frombuffer(upload.getvalue(),np.uint8),flag)
    if image is None: raise ValueError(f"Could not decode {upload.name}")
    return image

def read_parts(raw):
    obj=json.loads(raw)
    if not isinstance(obj,dict) or not obj: raise ValueError("Invalid part mapping JSON")
    return next(iter(obj.values()))

st.sidebar.header("Input files")
real_f=st.sidebar.file_uploader("Real photograph",type=["png","jpg","jpeg"])
cad_f=st.sidebar.file_uploader("CAD rendering",type=["png","jpg","jpeg"])
mask_f=st.sidebar.file_uploader("CAD part mask",type=["bmp","png"])
json_f=st.sidebar.file_uploader("Part mapping JSON",type=["json"])

if all([real_f,cad_f,mask_f,json_f]):
    try:
        real=decode(real_f,cv2.IMREAD_COLOR)
        cad=decode(cad_f,cv2.IMREAD_COLOR)
        mask=decode(mask_f,cv2.IMREAD_UNCHANGED)
        parts=read_parts(json_f.getvalue().decode("utf-8-sig"))
        labels=mask_labels(mask)
        if labels.shape[:2] != cad.shape[:2]:
            st.error("CAD mask and CAD image dimensions differ."); st.stop()
        st.subheader("JSON-to-mask audit")
        vals=set(np.unique(labels).tolist())
        audit=[{"Part":p["Name"],"Stencil":int(p["StencilValue"]),
                "Mask pixels":int(np.count_nonzero(labels==int(p["StencilValue"]))),
                "Mask mapping":"Available" if int(p["StencilValue"]) in vals else "Missing from mask"} for p in parts]
        df=pd.DataFrame(audit)
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button("Download mask audit CSV",df.to_csv(index=False),"mask_audit.csv","text/csv")
        st.subheader("Four front M8 fastener sample")
        st.warning("Sample-specific texture heuristic only. It is not validated for other parts, views, cameras or lighting.")
        targets={30:"Bolts_M8_6 (upper-left)",31:"Bolts_M8_5 (upper-right)",
                 28:"Bolts_M8_4 (lower-left)",29:"Bolts_M8_3 (lower-right)"}
        annotated=real.copy(); rows=[]
        for value,name in targets.items():
            r=inspect_front_fastener(real,labels,value); bbox=r["bbox"]; status=r["status"]
            rows.append({"Part":name,"Stencil":value,"Status":status,
                         "Texture std":round(r["texture_std"],2) if r["texture_std"] is not None else None})
            if bbox:
                x,y,w,h,_=bbox; color=(0,200,0) if status.startswith("Present") else (0,0,255)
                cv2.rectangle(annotated,(x,y),(x+w,y+h),color,5)
                cv2.putText(annotated,status.split(" (")[0],(x,max(35,y-12)),
                            cv2.FONT_HERSHEY_SIMPLEX,.9,color,2,cv2.LINE_AA)
        result=pd.DataFrame(rows)
        st.dataframe(result,use_container_width=True,hide_index=True)
        st.download_button("Download fastener results CSV",result.to_csv(index=False),"front_fastener_results.csv","text/csv")
        a,b=st.columns(2)
        with a: st.image(cv2.cvtColor(cad,cv2.COLOR_BGR2RGB),caption="CAD reference",use_container_width=True)
        with b: st.image(cv2.cvtColor(annotated,cv2.COLOR_BGR2RGB),caption="Real image — green present / red absent",use_container_width=True)
        st.info("Missing stencil pixels indicate a mask/data issue, not physical absence. All other components need a dedicated detector or human review.")
    except Exception as e: st.exception(e)
else:
    st.write("Upload the four assignment files to audit all JSON mappings and inspect the four front M8 fastener locations.")
