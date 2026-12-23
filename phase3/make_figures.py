"""Regenerate three vector figures. Run after reproduce.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.colors import ListedColormap, BoundaryNorm
import sys
here=Path(__file__).resolve().parent
dest=Path(sys.argv[1]) if len(sys.argv)>1 else here
dest.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
d=pd.read_csv(here/'phase3_scores_long.csv',dtype=str).fillna('')
b=pd.read_csv(here/'phase3_bounds.csv')
# Methodology
fig,ax=plt.subplots(figsize=(10.2,9.8)); ax.set_xlim(0,10);ax.set_ylim(0,10);ax.axis('off')
def box(x,y,w,h,title,detail,color='#e8f2f7',edge='#24566b'):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.06,rounding_size=.10',facecolor=color,edgecolor=edge,linewidth=1.15))
    ax.text(x+w/2,y+h*.69,title,ha='center',va='center',fontweight='bold',fontsize=11,color='#12384a')
    ax.text(x+w/2,y+h*.31,detail,ha='center',va='center',fontsize=9.1,linespacing=1.27,color='#263c49')
def arrow(x1,y1,x2,y2):ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops={'arrowstyle':'-|>','lw':1.35,'color':'#597487','shrinkA':3,'shrinkB':4})
box(.5,8.93,9,0.82,'Reference robot','Public-facing mobile manipulator; human proximity; frontier-model assumption')
box(.5,7.55,4.35,1.03,'Failure-mode taxonomy','12 parent modes; 18 submodes\nL1 foundation • L2 interpretation\nL3 control • L4 physical')
box(5.15,7.55,4.35,1.03,'Governance corpus','4 stacks; 8 coded entries\nCutoff: 18 December 2026')
for x in (2.67,7.32):arrow(5,8.93,x,8.58);arrow(x,7.55,5,7.17)
box(.5,6.23,9,.92,'Stack–submode coding matrix','4 × 18 = 72 pairs; D3 and D4 (0–3 or U); highest supported score within stack')
arrow(5,6.23,5,5.91)
box(.5,4.90,9,.98,'Original coding and adjudication','10 calibration pairs; 62 post-calibration pairs; 17 flagged rows\nArchived paired ratings and consensus matrix retained')
arrow(5,4.90,5,4.56)
box(.5,3.50,9,1.02,'Targeted EU legal reassessment','18 EU pairs; 36 dimension records; separate rating agreement\n12 updated scores; version and applicability review',color='#fdf0d9',edge='#9e6b23')

box(.5,2.13,4.35,1.02,'Partial identification','134 numeric; 10 unresolved records\nParent-weighted means; U bounded over 0–3')
box(5.15,2.13,4.35,1.02,'Sensitivity analyses','Weights, stack composition, temporal scope,\npaired-score and alternative applicability bounds')
for x in (2.67,7.32):arrow(5,3.50,x,3.15);arrow(x,2.13,5,1.76)
box(.5,.67,9,1.05,'Engineering interpretation','Governance gaps and seven candidate verification tests; illustrative eldercare scenario\nNo validation on physical robots',color='#ecf2eb',edge='#4b7560')
fig.savefig(dest/'Figure1_Methodology.pdf',bbox_inches='tight');plt.close(fig)
# matrix
stacks=['EU','US','China','Frontier labs']
modes=d[d.dimension.eq('D3') & d['stack'].eq('EU')].submode.tolist()
names=d[d.dimension.eq('D3') & d['stack'].eq('EU')].name.tolist()
fig,axs=plt.subplots(1,2,figsize=(12,9.0),sharey=True,gridspec_kw={'wspace':.10})
cmap=ListedColormap(['#f1f4f7','#b6deef','#49a9d4','#155477','#a2adb8']); norm=BoundaryNorm(np.arange(-.5,5.5),5)
for ax,dim,title in zip(axs,['D3','D4'],['A  Technical specificity (D3)','B  Testability (D4)']):
    q=d[d.dimension.eq(dim)].set_index(['submode','stack'])
    arr=np.array([[4 if q.loc[(m,st),'proposed_score']=='U' else int(q.loc[(m,st),'proposed_score']) for st in stacks] for m in modes])
    ax.imshow(arr,cmap=cmap,norm=norm,aspect='auto')
    ax.set_xticks(range(4),['EU','US','China','Labs']);ax.set_yticks(range(18),[f'{m}  {n}' for m,n in zip(modes,names)],fontsize=9.0)
    ax.set_title(title,fontsize=12,fontweight='bold',pad=10)
    ax.set_xticks(np.arange(-.5,4,1),minor=True); ax.set_yticks(np.arange(-.5,18,1),minor=True)
    ax.grid(which='minor',color='white',lw=1.2);ax.tick_params(which='both',length=0)
    for i,m in enumerate(modes):
        for j,st in enumerate(stacks):
            r=q.loc[(m,st)];v=r.proposed_score+('†' if st=='EU' and r.proposed_status=='S1' else '')
            ax.text(j,i,v,ha='center',va='center',fontsize=11,fontweight='bold',color='white' if arr[i,j]==3 else '#14283b')
    for y in (4.5,7.5,11.5):ax.axhline(y,color='#213748',lw=1.7)
for y,txt in zip([2,6,9.5,14.5],['L1 · Outer','L2 · Middle','L3 · Middle','L4 · Outer']):
    axs[1].text(3.65,y,txt,va='center',ha='left',fontsize=9,fontweight='bold',clip_on=False)
fig.subplots_adjust(left=.36,right=.90,bottom=.10,top=.94)
fig.legend(handles=[Patch(facecolor=cmap(i),edgecolor='#789',label=t) for i,t in enumerate(['0 Absent','1 General/documentary','2 Explicit/defined test','3 Detailed/reproducible','U Unresolved'])],loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.60,.015),fontsize=9)
fig.savefig(dest/'Figure2_Governance_Matrix.pdf',bbox_inches='tight');plt.close(fig)
# intervals
fig,axs=plt.subplots(1,2,figsize=(12.3,5.4),gridspec_kw={'width_ratios':[1.02,1.1]})
ax=axs[0]
scens=['Phase 3 reassessment','Omit EU','Omit US','Omit China','Omit Frontier labs','Combined pre-adjudication strict']
colors={'D3':'#17647d','D4':'#ba6911'}
for i,sc in enumerate(scens):
 for dim,off in [('D3',-.15),('D4',.15)]:
  r=b[(b.analysis==sc)&(b.dimension==dim)&(b.threshold=='ordinal')].iloc[0]
  lo,hi=r.contrast_lo,r.contrast_hi
  ax.plot([lo,hi],[i+off,i+off],lw=4,color=colors[dim],solid_capstyle='round',label=dim if i==0 else None)
ax.axvline(0,color='#8f4350',ls='--',lw=1.2);ax.set_yticks(range(len(scens)),['All four stacks','Omit EU','Omit US','Omit China','Omit labs','Strict pre-adjudication']);ax.invert_yaxis();ax.set_xlabel('Outer − middle contrast (0–3 scale)');ax.set_title('A  Contrast bounds',fontweight='bold');ax.grid(axis='x',alpha=.2);ax.legend(frameon=False,loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2)
ax=axs[1];offs=[-.27,-.09,.09,.27];co=['#17647d','#78b9d4','#ba6911','#e3b04c']
for i,st in enumerate(stacks):
 for j,(dim,grp) in enumerate([('D3','left'),('D3','right'),('D4','left'),('D4','right')]):
  r=b[(b.analysis==st+' only')&(b.dimension==dim)&(b.threshold=='ordinal')].iloc[0];lo,hi=r[grp+'_lo'],r[grp+'_hi']
  ax.plot([i+offs[j]]*2,[lo,hi],color=co[j],lw=3.2,solid_capstyle='round');ax.scatter([i+offs[j]]*2,[lo,hi],color=co[j],s=20,zorder=3,label=(dim+' '+('outer' if grp=='left' else 'middle')) if i==0 else None)
ax.set_xticks(range(4),['EU','US','China','Labs']);ax.set_ylim(-.08,2.55);ax.set_ylabel('Parent-weighted mean score');ax.set_title('B  Stack-level group profiles',fontweight='bold');ax.grid(axis='y',alpha=.2);ax.legend(frameon=False,ncol=2,loc='upper right',fontsize=8)
fig.subplots_adjust(wspace=.40,left=.15,right=.98,bottom=.20,top=.90)
fig.savefig(dest/'Figure3_Governance_Contrasts.pdf',bbox_inches='tight');plt.close(fig)
