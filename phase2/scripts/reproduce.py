"""Reproduce the PUBLIC four-stack scoring-record computational audit.

No legal adjudication or original human rating provenance is verified by this code.
"""
from __future__ import annotations
import csv
import subprocess
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import pandas as pd
import numpy as np
root = Path(__file__).resolve().parents[1]
data_path = root/"data/final_adjudicated_matrix_4stack.csv"
out = root/"generated"
out.mkdir(exist_ok=True)
with data_path.open() as f:
    rows=list(csv.DictReader(f))
stacks=sorted({r["Stack"] for r in rows})
assert len(rows)==72 and len(stacks)==4
assert len({(r["Stack"],r["Submode"]) for r in rows})==72
assert Counter(r["Phase"] for r in rows)=={"PILOT":10,"BLINDED":62}
assert sum(r["Final_"+d]=="U" for r in rows for d in ("D3","D4"))==3
assert sum(r[d+"_Score_A"]!=r[d+"_Score_B"] for r in rows for d in ("D3","D4"))==19
assert sum(r["Adjudicated"].lower()=="true" for r in rows)==17
counts=Counter(r["Parent"] for r in rows if r["Stack"]==stacks[0])
def bound(r,d,mode):
    if mode=="adjudicated_consensus":
        x=r["Final_"+d]
        return (0,3) if x=="U" else (int(x),int(x))
    a,b=r[d+"_Score_A"],r[d+"_Score_B"]
    if a==b and a!="U": return int(a),int(a)
    if mode=="strict_partial_id" or "U" in (a,b): return 0,3
    return min(int(a),int(b)),max(int(a),int(b))
records=[]
for mode in ("strict_partial_id","coder_interval","adjudicated_consensus"):
    for d in ("D3","D4"):
        for t in (1,2,3,"ordinal"):
            for omit in ("none",*stacks):
                means=[]
                for g in ("outer","middle"):
                    sel=[r for r in rows if r["Stack"]!=omit and r["Group"]==g]
                    w=[F(1,counts[r["Parent"]]) for r in sel]
                    b=[bound(r,d,mode) for r in sel]
                    if t!="ordinal": b=[(int(x>=t),int(y>=t)) for x,y in b]
                    means.append(tuple(sum(v*a[i] for v,a in zip(w,b))/sum(w) for i in (0,1)))
                (ol,oh),(ml,mh)=means
                cl,ch=ol-mh,oh-ml
                records.append(dict(mode=mode,dimension=d,threshold=str(t),omitted_stack=omit,
                    outer_lo=round(float(ol),4),outer_hi=round(float(oh),4),
                    middle_lo=round(float(ml),4),middle_hi=round(float(mh),4),
                    contrast_lo=round(float(cl),4),contrast_hi=round(float(ch),4),
                    sign_identified_positive=cl>0))
df=pd.DataFrame(records)
df.to_csv(out/"bounds_verified.csv",index=False)
legacy=pd.read_csv(root/"archive/recomputed_bounds_4stack.csv",dtype={"threshold":str})
keys=["mode","dimension","threshold","omitted_stack"]
nums=["outer_lo","outer_hi","middle_lo","middle_hi","contrast_lo","contrast_hi"]
match=df.merge(legacy,on=keys,suffixes=("_new","_old"),validate="one_to_one")
assert len(match)==len(df)==len(legacy)==120
for c in nums:
    assert np.allclose(match[c+"_new"],match[c+"_old"],atol=0.00011,rtol=0),c
# Original float implementation can flag a mathematically zero lower bound positive.
changed=match[match.sign_identified_positive_new!=match.sign_identified_positive_old]
print("120 archived numeric bounds reproduced; exact arithmetic corrects",len(changed),"zero-edge sign label(s).")
if len(changed): print(changed[keys+["contrast_lo_new","sign_identified_positive_old","sign_identified_positive_new"]].to_string(index=False))
subprocess.run([sys.executable,str(root/"scripts/replay_agreement.py"),str(data_path),str(out)],check=True)
agreement=pd.read_csv(out/"agreement_summary.csv")
reference=pd.read_csv(root/"archive/table_irr_summary.csv").replace({"Blinded 62 pairs":"Post-calibration 62 pairs"})
pd.testing.assert_frame_equal(agreement,reference,check_dtype=False)
print("Six agreement summaries, including percentile intervals, match the archived numeric output.")
with (out/"sensitivity_audit.log").open("w") as f:
    subprocess.run([sys.executable,str(root/"scripts/check_sensitivity.py"),str(data_path)],cwd=out,stdout=f,check=True)
pd.testing.assert_frame_equal(pd.read_csv(out/"sensitivity_audit.csv"),pd.read_csv(root/"results/sensitivity_audit.csv"),check_dtype=False)
print("Additional sensitivity sweep matches frozen scenario table.")
subprocess.run([sys.executable,str(root/"scripts/make_figures.py"),str(data_path),str(out/"bounds_verified.csv"),str(out)],check=True)
print("Generated plots and tables:",out)
