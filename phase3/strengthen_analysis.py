"""Post-hoc analytical checks of the unchanged Phase 3 matrix.
No new source assessments, individual ratings, or adjudication decisions.
All interval arithmetic is exact. Run from any directory.
"""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import csv, hashlib, math, itertools
HERE=Path(__file__).resolve().parent
M=HERE/'phase3_scores_long.csv'
EXPECTED='1e29956dc84d7fc63930cc7fe25022bc5b3ce40a1bc010f003338042b99d1f9e'
assert hashlib.sha256(M.read_bytes()).hexdigest()==EXPECTED, 'Phase 3 source matrix differs from frozen input'
rows=list(csv.DictReader(M.open()))
assert len(rows)==144
key={(r['row_id'],r['dimension']):r for r in rows}
assert len(key)==144
stacks=list(dict.fromkeys(r['stack'] for r in rows))
parents=list(dict.fromkeys(r['parent'] for r in rows))
subcounts=Counter(r['parent'] for r in rows if r['stack']=='EU' and r['dimension']=='D3')
def b(r):
    v=r['proposed_score']
    return (0,3) if v=='U' else (int(v),int(v))
def weight(r, rr, mode='parent'):
    return F(1,subcounts[r['parent']]) if mode=='parent' else F(1)
def mean(rr,func=b,mode='parent'):
    w=[weight(r,rr,mode) for r in rr]
    z=[func(r) for r in rr]
    return tuple(sum(a*x[i] for a,x in zip(w,z))/sum(w) for i in range(2))
def contrast(d,omit=(),func=b,sel=stacks):
    rr=[[r for r in rows if r['dimension']==d and r['group']==g and r['parent'] not in omit and r['stack'] in sel] for g in ['outer','middle']]
    a,c=(mean(x,func) for x in rr)
    return a[0]-c[1],a[1]-c[0]
def numeric_pair(v):return [float(v[0]),float(v[1])]
def fmt(v):return f'[{float(v[0]):+.3f}, {float(v[1]):+.3f}]'
def record(name,d,v,**kw):
    return dict(analysis=name,dimension=d,**kw,lower=float(v[0]),upper=float(v[1]),direction='positive' if v[0]>0 else 'negative' if v[1]<0 else 'indeterminate')
def write(name,records):
    with (HERE/name).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(records[0]));wr.writeheader();wr.writerows(records)
out=[]
for d in ['D3','D4']:
    for name,omit in [('Primary',()),*[(f'Omit {p}',(p,)) for p in parents],('Omit FM12',('FM12',)),('Omit FM1 and FM12',('FM1','FM12')),('Omit FM1, FM2 and FM12',('FM1','FM2','FM12'))]:
        if name=='Omit FM12' and any(r['analysis']==name and r['dimension']==d for r in out):continue
        out.append(record(name,d,contrast(d,omit),omitted_parents=';'.join(omit)))
    # Scope stress test: all cells in the China stack can remain at their
    # existing levels or be raised by additional eligible provisions. No
    # actual omission score, or applicability determination, is implied.
    def open_china(r):
        lo,hi=b(r)
        return (lo,3) if r['stack']=='China' else (lo,hi)
    out.append(record('China all submodes open upward',d,contrast(d,func=open_china),omitted_parents=''))
    # Three threshold contrasts bound ANY nondecreasing coding of ordinal
    # categories with f(0)=0 and f(3)=3. Extreme increments are 3 on one
    # threshold and 0 on the others; strictly increasing maps approach them.
    vals=[contrast(d,func=lambda r,t=t:tuple(int(x>=t) for x in b(r))) for t in (1,2,3)]
    out.append(record('All nondecreasing score mappings 0 to 3',d,(3*min(v[0] for v in vals),3*max(v[1] for v in vals)),omitted_parents=''))
write('additional_robustness.csv',out)
for r in out:
    if r['dimension']=='D3':print(r['analysis'],fmt((r['lower'],r['upper'])))
# Joint score coverage: both scores >=2, or to distinguish the mismatch
# where D4>=2 despite D3<=1. A joint condition is not evidence that the
# same provision supplies a failure-specific test.
joint=[]
for scope in ['All',*stacks]:
 for group in ['outer','middle','all']:
    rr=[r for r in rows if r['dimension']=='D3' and (scope=='All' or r['stack']==scope) and (group=='all' or r['group']==group)]
    for name,pred in [('D3>=2 and D4>=2',lambda a,c:a>=2 and c>=2),('D3<=1 and D4>=2',lambda a,c:a<=1 and c>=2),('D3>=2 and D4<=1',lambda a,c:a>=2 and c<=1),('D3<=1 and D4<=1',lambda a,c:a<=1 and c<=1)]:
        def jointb(r):
            a,c=b(r),b(key[r['row_id'],'D4'])
            vals=[int(pred(x,y)) for x,y in itertools.product(range(a[0],a[1]+1),range(c[0],c[1]+1))]
            return min(vals),max(vals)
        lo,hi=mean(rr,jointb)
        cl=sum(jointb(r)[0] for r in rr);ch=sum(jointb(r)[1] for r in rr)
        joint.append(dict(stack_scope=scope,group=group,condition=name,pairs=len(rr),count_lower=cl,count_upper=ch,weighted_lower=float(lo),weighted_upper=float(hi)))
write('joint_coverage.csv',joint)
for r in joint:
 if r['stack_scope']=='All':print(r)
# Tipping point: minimal distinct resolved cells changed in the adverse
# direction by one category, holding all unresolved cell ranges unchanged.
# Greedy selection is exact for uniform unit costs with additive effects.
for d in ['D3','D4']:
    gap=contrast(d)[0]
    choices=[]
    for r in rows:
        if r['dimension']!=d or r['proposed_score']=='U':continue
        score=int(r['proposed_score'])
        adverse=(r['group']=='outer' and score>0) or (r['group']=='middle' and score<3)
        if adverse:choices.append((F(1,24*subcounts[r['parent']]),r['row_id'],score,r['group']))
    choices.sort(reverse=True)
    selected=[];left=gap
    for w,rid,score,g in choices:
        if left<=0:break
        left-=w; selected.append((rid,score,score-1 if g=='outer' else score+1,float(w)))
    print('One-category adverse changes:',d,'initial lower',float(gap),'minimum',len(selected),'result',float(left),selected)
    if d=='D3':
        write('tipping_point_example.csv',[dict(row_id=rid,dimension=d,recorded_score=s,hypothetical_score=t,lower_bound_reduction=w)for rid,s,t,w in selected])
        write('tipping_point_summary.csv',[dict(dimension=d,initial_lower=float(gap),minimum_distinct_one_category_edits=len(selected),resulting_lower=float(left))])
# Maximum possible number / share of score-3 records over entire matrix.
maxrows=[]
for d in ['D3','D4']:
 rr=[r for r in rows if r['dimension']==d]
 resolved=sum(r['proposed_score']!='U' for r in rr)
 lo,hi=mean(rr,lambda r:tuple(int(x==3) for x in b(r)))
 a=sum(b(r)[0]==3 for r in rr); c=sum(b(r)[1]==3 for r in rr)
 maxrows.append(dict(dimension=d,total=len(rr),resolved=resolved,count_lower=a,count_upper=c,unweighted_lower=a/len(rr),unweighted_upper=c/len(rr),weighted_lower=float(lo),weighted_upper=float(hi)))
write('maximum_score_bounds.csv',maxrows)
print(maxrows)
