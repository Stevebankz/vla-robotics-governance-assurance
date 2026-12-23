"""Generate vector figures from archived scores and bounds; no inference about coder provenance."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
mat=pd.read_csv(sys.argv[1],dtype=str)
bounds=pd.read_csv(sys.argv[2])
out=Path(sys.argv[3]);out.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,'ps.fonttype':42,'font.size':10})
stacks=['EU','US','China','Frontier labs']
modes=mat[mat.Stack=='EU'].Submode.tolist()
names=mat[mat.Stack=='EU'].Submode_Name.tolist()
layers=mat[mat.Stack=='EU'].Layer.tolist()
fig, axes=plt.subplots(1,2,figsize=(12.6,10),gridspec_kw={'wspace':.13})
fig.subplots_adjust(left=.37,right=.97,bottom=.14,top=.92)
colors=['#F1F4F7','#C8E4EC','#4FADC5','#075879','#CBC9D0']
cmap=ListedColormap(colors);norm=BoundaryNorm(np.arange(-.5,5.5),5)
# Only the four dimension scores elevated relative to the recorded operative alternatives get dagger.
s1={('D3','EU','FM7'),('D3','EU','FM11a'),('D3','EU','FM11b'),('D4','EU','FM11b')}
for ax,dim,title in zip(axes,['D3','D4'],['(A) Technical specificity (D3)','(B) Testability (D4)']):
 vals=mat.pivot(index='Submode',columns='Stack',values='Final_'+dim).loc[modes,stacks]
 z=vals.map(lambda v:4 if v=='U' else int(v)).to_numpy() if hasattr(vals,'map') else vals.applymap(lambda v:4 if v=='U' else int(v)).to_numpy()
 ax.imshow(z,cmap=cmap,norm=norm,aspect='auto')
 ax.set_xticks(range(4),[s.replace('Frontier labs','Labs') for s in stacks],fontweight='bold')
 ax.set_yticks(range(18),[f'{m} — {n}' if dim=='D3' else '' for m,n in zip(modes,names)])
 ax.tick_params(axis='both',length=0,pad=6)
 ax.set_title(title,fontsize=12,fontweight='bold',pad=13)
 for j,m in enumerate(modes):
  for i,st in enumerate(stacks):
   r=mat[(mat.Submode==m)&(mat.Stack==st)].iloc[0]
   label=vals.loc[m,st]+('*' if r.Adjudicated.lower()=='true' else '')+('†' if (dim,st,m) in s1 else '')
   ax.text(i,j,label,ha='center',va='center',fontsize=11,fontweight='bold',color=('white' if z[j,i]==3 else '#172D3A'))
 for x in np.arange(.5,3.5):ax.axvline(x,color='white',linewidth=.9)
 for y in np.arange(.5,17.5):ax.axhline(y,color='white',linewidth=.9)
 for y in (4.5,7.5,11.5):ax.axhline(y,color='#304B5A',linewidth=1.9)
 for spine in ax.spines.values():spine.set_color('#304B5A');spine.set_linewidth(.7)
 if dim=='D4':
  for y,l,g in [(2,'L1','outer'),(6,'L2','middle'),(9.5,'L3','middle'),(14.5,'L4','outer')]:
   ax.text(3.64,y,f'{l}\n({g})',va='center',ha='left',fontsize=9,color='#304B5A',clip_on=False)
fig.subplots_adjust(right=.92)
handles=[Patch(facecolor=c,edgecolor='#64748B',label=l) for c,l in zip(colors,['0: Absent','1: General / documentary','2: Specific / defined','3: Detailed / reproducible','U: Unresolved'])]
fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.50,.058),ncol=3,fontsize=9,frameon=False,columnspacing=1.6)
fig.text(.5,.034,'* Flagged row reviewed in the recorded scoring workflow (17 rows).  † Score elevated under the S1 scenario.',ha='center',fontsize=9,color='#304B5A')
fig.savefig(out/'Figure1_VLA_Governance_Matrix.pdf',bbox_inches='tight',pad_inches=.12)
fig.savefig(out/'preview_fig1.png',dpi=135,bbox_inches='tight',pad_inches=.12)
plt.close(fig)
# Figure 2: Forest plot and stack-level mean intervals; no equivalence claims or midpoint imputation.
fig,(a,b)=plt.subplots(1,2,figsize=(12.4,5.5),gridspec_kw={'width_ratios':[1.1,1],'wspace':.32})
fig.subplots_adjust(left=.15,right=.98,bottom=.23,top=.91)
rows=['none','EU','US','China','Frontier labs']
ylabs=['All four stacks','Omit EU','Omit US','Omit China','Omit labs']
styles=[('strict_partial_id','D3','#A0A9B6','D3: strict pre-review',.24,'--'),('adjudicated_consensus','D3','#075879','D3: final matrix',0,'-'),('adjudicated_consensus','D4','#AC6300','D4: final matrix',-.24,'-')]
for ix,key in enumerate(rows):
 y=len(rows)-1-ix
 for mode,dim,c,lab,dy,ls in styles:
  r=bounds[(bounds['mode']==mode)&(bounds.dimension==dim)&(bounds.threshold=='ordinal')&(bounds.omitted_stack==key)].iloc[0]
  lo,hi=r.contrast_lo,r.contrast_hi
  a.plot([lo,hi],[y+dy,y+dy],c=c,lw=2.8,ls=ls,solid_capstyle='round',zorder=3)
  a.plot([lo,hi],[y+dy,y+dy],'|',c=c,ms=6,mew=1.5,zorder=3)
  if abs(hi-lo)<1e-9:a.plot(lo,y+dy,'o',c=c,ms=5,zorder=4)
a.axvline(0,color='#8C3C3C',ls=':',lw=1.4)
a.set_yticks(range(len(rows))[::-1],ylabs)
a.set_xlim(-.21,1.02);a.set_xticks(np.arange(-.2,1.01,.2));a.set_ylim(-.6,4.6)
a.set_xlabel('Outer − middle contrast (0–3 scale)')
a.set_title('(A) Pooled and leave-one-stack-out bounds',fontsize=11,fontweight='bold',pad=12)
a.grid(axis='x',alpha=.23);a.tick_params(axis='y',length=0)
a.legend(handles=[Line2D([0],[0],color=c,lw=2.8,ls=ls,label=lab) for _,_,c,lab,_,ls in styles],loc='upper center',bbox_to_anchor=(.5,-.19),frameon=False,ncol=1,fontsize=9)
ct=mat[mat.Stack=='EU'].groupby('Parent').size().to_dict()
styles2=[('D3','outer','#075879','o','D3 outer'),('D3','middle','#4FADC5','s','D3 middle'),('D4','outer','#AC6300','^','D4 outer'),('D4','middle','#E3AC4F','D','D4 middle')]
for j,st in enumerate(stacks):
 for i,(d,g,c,mark,label) in enumerate(styles2):
  rr=mat[(mat.Stack==st)&(mat.Group==g)]
  w=np.array([1/ct[v] for v in rr.Parent]);v=pd.to_numeric(rr['Final_'+d],errors='coerce')
  lo=np.average(v.fillna(0),weights=w);hi=np.average(v.fillna(3),weights=w)
  xx=j+(i-1.5)*.17
  if hi>lo:
   b.vlines(xx,lo,hi,color=c,lw=2.3,zorder=3)
   b.plot([xx,xx],[lo,hi],'_',color=c,ms=8,mew=1.8,zorder=4)
  else:b.plot(xx,lo,marker=mark,ms=7,color=c,markeredgecolor='#344656',markeredgewidth=.4,zorder=4)
b.set_xticks(range(4),['EU','US','China','Labs'])
b.set_ylim(-.05,2.08);b.set_xlim(-.5,3.5)
b.set_ylabel('Weighted mean score (0–3 scale)')
b.set_title('(B) Stack-level outer and middle profiles',fontsize=11,fontweight='bold',pad=12)
b.grid(axis='y',alpha=.23)
b.legend(handles=[Line2D([0],[0],color=c,marker=mk,linestyle='None',label=lab,markersize=6) for _,_,c,mk,lab in styles2],loc='upper center',bbox_to_anchor=(.5,-.17),ncol=2,frameon=False,fontsize=9)
for ax in (a,b):
 for side in ('top','right'):ax.spines[side].set_visible(False)
 for side in ('bottom','left'):ax.spines[side].set_color('#566976')
fig.savefig(out/'Figure2_VLA_Governance_Contrasts.pdf',bbox_inches='tight',pad_inches=.14)
fig.savefig(out/'preview_fig2.png',dpi=140,bbox_inches='tight',pad_inches=.14)
plt.close(fig)
