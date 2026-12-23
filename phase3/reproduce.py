"""Calculate descriptive bounds from the author-approved Phase 3 decisions.

No scores are adjudicated by this script. It reads the extracted decisions and
preserves Phase 2 historical scores. Human approval was reported by the study lead; signed declarations and original HTML hashes were not independently verified.
Run: python reproduce.py
"""
import csv
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

here = Path(__file__).resolve().parent
rows = list(csv.DictReader((here / 'phase3_scores_long.csv').open()))
assert len(rows) == 144 and len({(r['row_id'], r['dimension']) for r in rows}) == 144
assert sum(r['archived_score'] != r['proposed_score'] for r in rows) == 12
assert sum(r['proposed_score'] == 'U' for r in rows) == 10
stacks = list(dict.fromkeys(r['stack'] for r in rows))
n = Counter(r['parent'] for r in rows if r['stack'] == 'EU' and r['dimension'] == 'D3')
def numeric(v):
    return (0, 3) if v == 'U' else (int(v), int(v))
paired = {(r['row_id'],r['dimension']):r for r in csv.DictReader((here/'paired_ratings.csv').open())}
def bounds(r, mode):
    if mode in ('strict','coder_range'):
        p=paired[r['row_id'],r['dimension']]
        u,v=p['coder_A'],p['coder_B']
        if u=='U' or v=='U': return (0,3)
        if u==v: return numeric(u)
        return (0,3) if mode=='strict' else tuple(sorted((int(u),int(v))))
    if mode == 'archived':
        return numeric(r['archived_score'])
    b = numeric(r['proposed_score'])
    if mode == 'operative' and r['stack'] == 'EU':
        if r['proposed_status'] == 'S1':
            return numeric(r['operative_if_S1'])
        if r['narrative_operative_if_U']:
            return numeric(r['narrative_operative_if_U'])
    if mode == 'fm12b_general' and r['stack']=='EU' and r['submode']=='FM12b' and r['dimension']=='D3':
        return (1,1)
    if mode == 'conditional' and r['narrative_operative_if_U']:
        return (1, 2)
    if mode == 'china_open' and r['stack'] == 'China' and r['submode'] in ('FM12a','FM12b','FM12c'):
        return (b[0], 3)
    if mode == 'cap' and r['dimension'] == 'D4':
        q = numeric(bykey[r['row_id'], 'D3']['proposed_score'])
        return (min(b[0], 1) if q[0] <= 1 else b[0], min(b[1], 1) if q[1] <= 1 else b[1])
    return b
bykey = {(r['row_id'],r['dimension']):r for r in rows}
def mean(d, group, sel, mode, threshold=None, eq=False):
    rr = [r for r in rows if r['dimension'] == d and r['stack'] in sel and group in (r['group'],r['layer'])]
    ws = [F(1, 1 if eq else n[r['parent']]) for r in rr]
    bs = [bounds(r, mode) for r in rr]
    if threshold is not None:
        bs = [tuple(int(x >= threshold) for x in b) for b in bs]
    return tuple(sum(w * b[i] for w,b in zip(ws,bs))/sum(ws) for i in (0,1))

def contrast(label,d,sel=stacks,mode='proposed',threshold=None,eq=False,groups=('outer','middle')):
    a,b = [mean(d,g,sel,mode,threshold,eq) for g in groups]
    lo,hi = a[0]-b[1], a[1]-b[0]
    return dict(analysis=label,dimension=d,threshold='ordinal' if threshold is None else threshold,
                left_group=groups[0],right_group=groups[1],stack_scope='; '.join(sel),
                left_lo=float(a[0]),left_hi=float(a[1]),right_lo=float(b[0]),right_hi=float(b[1]),
                contrast_lo=float(lo),contrast_hi=float(hi),direction='positive' if lo>0 else 'negative' if hi<0 else 'indeterminate')

out=[]
for d in ('D3','D4'):
    for t in (None,1,2,3):
        out.extend([contrast('Archived Phase 2',d,mode='archived',threshold=t),contrast('Phase 3 reassessment',d,threshold=t)])
        for stk in stacks:
            out.append(contrast('Omit '+stk,d,sel=[x for x in stacks if x!=stk],threshold=t))
        out.append(contrast('Equal submode weighting',d,threshold=t,eq=True))
        out.append(contrast('EU and US',d,sel=['EU','US'],threshold=t))
        for mode,label in [('operative','Operative-only (using explicit S0 narrative for six U records)'),('conditional','Narrow conditional bounds [1,2] for six machinery U records'),('china_open','China FM12 open to 3')]:
            out.append(contrast(label,d,mode=mode,threshold=t))
        if d=='D4':out.append(contrast('Failure-specific D4 cap',d,mode='cap',threshold=t))
    for mode,label in [('strict','Combined pre-adjudication strict'),('coder_range','Combined pre-adjudication coder range')]:
        for t in (None,1,2,3):
            out.append(contrast(label,d,mode=mode,threshold=t))
    if d=='D3':
        for sel,label in [(stacks,'FM12b downgraded to 1 (all stacks)'),(['EU'],'FM12b downgraded to 1 (EU only)')]:
            out.append(contrast(label,d,mode='fm12b_general',sel=sel))
    for stk in stacks:
        out.append(contrast(stk+' only',d,sel=[stk]))
    for g in [('L1','L3'),('L4','L3'),('L4','L2')]:
        out.append(contrast('Layer contrast',d,groups=g))
with (here/'phase3_bounds.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=out[0]);wr.writeheader();wr.writerows(out)

layer=[]
for d in ('D3','D4'):
    for stk in stacks + ['All']:
        for g in ('L1','L2','L3','L4'):
            a,b=mean(d,g,stacks if stk=='All' else [stk],'proposed')
            layer.append(dict(stack=stk,dimension=d,layer=g,lower=float(a),upper=float(b)))
with (here/'phase3_layer_means.csv').open('w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=layer[0]);wr.writeheader();wr.writerows(layer)

for rec in out:
    if rec['threshold']=='ordinal' and rec['analysis'] in ('Archived Phase 2','Phase 3 reassessment'):
        print(rec['analysis'],rec['dimension'],f"[{rec['contrast_lo']:+.3f}, {rec['contrast_hi']:+.3f}]")
for d in ('D3','D4'):
    print(d,Counter(r['proposed_score'] for r in rows if r['dimension']==d))
