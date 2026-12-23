"""Reproduce descriptive sensitivity analyses from the supplied 4-stack final matrix.
The file is a scoring-data analysis; it does not establish human coding provenance.
Usage: python check_sensitivity.py path/to/final_adjudicated_matrix_4stack.csv
"""
from fractions import Fraction as F
from pathlib import Path
import csv, sys
from collections import Counter
p=Path(sys.argv[1])
with p.open() as f: data=list(csv.DictReader(f))
assert len(data)==72
stacks=list(dict.fromkeys(r['Stack'] for r in data))
assert len(stacks)==4
groups=['outer','middle']
cnt=Counter(r['Parent'] for r in data if r['Stack']==stacks[0])
print('Stacks',stacks,'parent counts',dict(cnt))
def bound(r,d,mode='final'):
 if mode=='final':
  x=r['Final_'+d]
  return (0,3) if x=='U' else (int(x),int(x))
 a,b=r[d+'_Score_A'],r[d+'_Score_B']
 if a==b and a!='U':return int(a),int(a)
 if mode=='strict' or 'U' in (a,b):return 0,3
 return min(int(a),int(b)),max(int(a),int(b))
def summary(d,sel=None,mode='final',eq_sub=False,th=None,mod=None,layers=None):
 sel=sel or stacks; ls=layers or groups
 out=[]
 for g in ls:
  rows=[r for r in data if r['Stack'] in sel and (r['Group']==g or r['Layer']==g)]
  B=[mod(r,d,bound(r,d,mode)) if mod else bound(r,d,mode) for r in rows]
  if th is not None: B=[(int(a>=th),int(b>=th)) for a,b in B]
  W=[F(1,1 if eq_sub else cnt[r['Parent']]) for r in rows]
  total=sum(W)
  out.append(tuple(sum(w*b[i] for w,b in zip(W,B))/total for i in (0,1)))
 return out
def contrast(B):
 a,b=B;return a[0]-b[1],a[1]-b[0]
def fmt(v): return f'[{float(v[0]):+.4f}, {float(v[1]):+.4f}]'
def calc(d,**kw):return contrast(summary(d,**kw))
def temporal(r,d,b):
 oper={'FM7':(1,2),'FM11a':(1,2),'FM11b':(1,1)}
 if r['Stack']=='EU' and r['Submode'] in oper:
  x=oper[r['Submode']][int(d[-1])-3];return x,x
 return b
def challenge(r,d,b):
 return (2,2) if d=='D3' and r['Stack']=='EU' and r['Submode'] in ('FM8a','FM8b','FM9') else b
def cn(r,d,b):
 return (b[0],3) if r['Stack']=='China' and r['Submode'] in ('FM12a','FM12b','FM12c') else b
def cap(r,d,b):
 if d!='D4':return b
 q=bound(r,'D3')
 return (min(b[0],1) if q[0]<=1 else b[0],min(b[1],1) if q[1]<=1 else b[1])
tests=[('Primary',{}),('Strict pre-adjudication',{'mode':'strict'}),('Coder range',{'mode':'coder'}),('Equal submode',{'eq_sub':True}),('EU/US',{'sel':['EU','US']}),('Temporal',{'mod':temporal}),('EU challenge',{'mod':challenge}),('China omitted measures',{'mod':cn}),('D4 cap',{'mod':cap})]
res=[]
for name,kw in tests:
 for d in ('D3','D4'):
  for th in (None,1,2,3):
   out=summary(d,th=th,**kw); c=contrast(out)
   res.append(dict(analysis=name,dimension=d,threshold='ordinal' if th is None else th,outer_lo=float(out[0][0]),outer_hi=float(out[0][1]),middle_lo=float(out[1][0]),middle_hi=float(out[1][1]),contrast_lo=float(c[0]),contrast_hi=float(c[1]),sign_determined=c[0]>0 or c[1]<0))
   if th is None or (th==2 and d=='D4'):print(name,d,th,fmt(c))
print('EU challenge only:',fmt(calc('D3',sel=['EU'],mod=challenge)))
for d in ('D3','D4'):
 print(d,'scores',Counter(r['Final_'+d] for r in data))
 for stk in stacks+[None,['EU','US']]:
  sel=[stk] if isinstance(stk,str) else stk
  B=summary(d,sel=sel,layers=['L1','L2','L3','L4'])
  print(stk,'layer means',*[fmt(v) for v in B])
 for l1,l2 in [('L1','L3'),('L4','L3'),('L4','L2')]:
  print(d,l1,l2,fmt(calc(d,layers=[l1,l2])))
print('D4=2 & D3=1',sum(r['Final_D4']=='2' and r['Final_D3']=='1' for r in data))
print('D4 cells changed by cap:',sum(cap(r,'D4',bound(r,'D4'))!=bound(r,'D4') for r in data))
print('Any disagreements',sum(r[d+'_Score_A']!=r[d+'_Score_B'] for r in data for d in ('D3','D4')))
# Map the maximum achievable reduction per single unit change to each full-weight cell.
# Repeated changes to the same ordinal cell are allowed up to its range. Threshold changes
# require adjacent-category crossings, so only immediate crossings count here.
for d,th in [('D3',None),('D3',2),('D4',1)]:
 lo=calc(d,th=th)[0]
 steps=[]
 for r in data:
  raw=r['Final_'+d]
  if raw=='U':continue
  x=int(raw);w=F(1,24*cnt[r['Parent']])
  if th is None:
   n=x if r['Group']=='outer' else 3-x
   steps.extend([w]*n)
  elif (r['Group']=='outer' and x==th) or (r['Group']=='middle' and x==th-1):
   steps.append(w)
 reduced=F(0)
 for i,w in enumerate(sorted(steps,reverse=True),1):
  reduced+=w
  if reduced>=lo:
   print('Min one-step modifications',d,th,i,'initial lower',float(lo),'reduction',float(reduced));break
with Path('sensitivity_audit.csv').open('w',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=res[0]);wr.writeheader();wr.writerows(res)
