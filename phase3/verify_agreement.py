"""Reproduce recorded agreement and row-bootstrap percentile intervals.
Use stage-specific input; numeric coefficients exclude pairs involving U.
Both dimensions move together within each of 5,000 row resamples.
Undefined coefficients (zero expected disagreement) are omitted from percentiles.
"""
from pathlib import Path
import csv
import numpy as np
HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader((HERE/'agreement_input_rows.csv').open()))
def metrics(data):
    a,b=data[:,0],data[:,1]
    num=(a>=0)&(b>=0)
    a,b=a[num],b[num]
    if not len(a):return [np.nan]*3
    mat=np.bincount(a*4+b,minlength=16).reshape(4,4).astype(float)
    O=mat/mat.sum();E=np.outer(O.sum(1),O.sum(0))
    weights=np.subtract.outer(np.arange(4),np.arange(4))
    def k(w):
        den=np.sum(E*w)
        return 1-np.sum(O*w)/den if den>0 else np.nan
    co=mat+mat.T; nc=co.sum(axis=1); N=nc.sum()
    mid=np.cumsum(nc)-nc/2
    dist=np.subtract.outer(mid,mid)**2
    Do=np.sum(co*dist)/N; De=np.sum((np.outer(nc,nc)-np.diag(nc))*dist)/(N*(N-1))
    return np.array([k(weights!=0),k(weights**2),1-Do/De if De>0 else np.nan])
out=[]
for stage in ['Original post-calibration','EU reassessment']:
    data=np.array([[int(r[key]) if r[key]!='U' else -1 for key in ['D3_A','D3_B','D4_A','D4_B']] for r in rows if r['stage']==stage])
    assert len(data)==(62 if stage.startswith('Original') else 18)
    idx=np.random.default_rng(42).integers(0,len(data),(5000,len(data)))
    for dim,col in [('D3',0),('D4',2)]:
        ab=data[:,col:col+2]; kv=metrics(ab)
        bs=np.array([metrics(ab[sample]) for sample in idx])
        ci=np.nanpercentile(bs,[2.5,97.5],axis=0)
        out.append(dict(stage=stage,dimension=dim,n_total=len(ab),n_numeric=int(((ab>=0).all(1)).sum()),exact_pct=100*(ab[:,0]==ab[:,1]).mean(),kappa=kv[0],kappa_w=kv[1],kw_lo=ci[0,1],kw_hi=ci[1,1],alpha=kv[2],alpha_lo=ci[0,2],alpha_hi=ci[1,2],kw_valid=int(np.isfinite(bs[:,1]).sum()),alpha_valid=int(np.isfinite(bs[:,2]).sum())))
with (HERE/'agreement_summary.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=out[0]);wr.writeheader();wr.writerows(out)
for r in out:print(r['stage'],r['dimension'],f"{r['kappa']:.3f}, {r['kappa_w']:.3f} [{r['kw_lo']:.3f}, {r['kw_hi']:.3f}], alpha {r['alpha']:.3f} [{r['alpha_lo']:.3f}, {r['alpha_hi']:.3f}]",r['kw_valid'],r['alpha_valid'])
