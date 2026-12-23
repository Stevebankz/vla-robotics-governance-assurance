"""Plot new, descriptive sensitivity and joint score intervals.
Run python make_strengthened_figure.py [output_directory]."""
from pathlib import Path
import csv, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
H=Path(__file__).resolve().parent
dest=Path(sys.argv[1]) if len(sys.argv)>1 else H
dest.mkdir(exist_ok=True,parents=True)
r=list(csv.DictReader((H/'additional_robustness.csv').open()))
j=list(csv.DictReader((H/'joint_coverage.csv').open()))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8.3,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'axes.labelsize':8.3,'xtick.labelsize':8,'ytick.labelsize':8,'axes.titleweight':'bold'})
blue='#17566C'; orange='#AC5B19';gray='#7D8590'
fig,(a,b)=plt.subplots(1,2,figsize=(7.45,5.25),gridspec_kw={'width_ratios':[1.05,1]})
sel=[q for q in r if q['dimension']=='D3' and q['analysis'] not in ('China all submodes open upward','All nondecreasing score mappings 0 to 3')]
labels=[q['analysis'].replace('Omit ','−').replace(' and ',', ').replace(', FM2, FM12','/FM2/FM12') for q in sel]
# explicit abbreviations fit in narrow panel
labels[-2]='−FM1/FM12';labels[-1]='−FM1/FM2/FM12'
for i,q in enumerate(sel):
    lo,hi=float(q['lower']),float(q['upper'])
    c=blue if lo>0 else orange
    a.plot([lo,hi],[i,i],color=c,lw=2.6 if i==0 else 1.8,solid_capstyle='round')
    a.scatter([lo,hi],[i,i],color=c,s=9,zorder=3)
a.set_yticks(range(len(sel)),labels);a.invert_yaxis();a.axvline(0,ls='--',lw=.9,c=gray)
a.set_xlim(-.03,.53);a.set_xticks([0,.1,.2,.3,.4,.5]);a.set_xlabel('Outer − middle contrast (D3)')
a.set_title('(A) Parent-mode exclusions',loc='left',pad=11)
a.grid(axis='x',alpha=.25)
conditions=['D3>=2 and D4>=2','D3<=1 and D4>=2','D3>=2 and D4<=1','D3<=1 and D4<=1']
group_labels=['Both ≥2','D4 ≥2 only','D3 ≥2 only','Neither ≥2']
for k,cond in enumerate(conditions):
    for grp,shift,c in [('outer',-.14,blue),('middle',.14,orange)]:
        q=next(x for x in j if x['stack_scope']=='All' and x['group']==grp and x['condition']==cond)
        y=k+shift
        lo,hi=100*float(q['weighted_lower']),100*float(q['weighted_upper'])
        b.plot([lo,hi],[y,y],color=c,lw=2.5,solid_capstyle='round')
        b.scatter([lo,hi],[y,y],color=c,s=14,zorder=3)
b.set_yticks(range(4),group_labels);b.invert_yaxis()
b.set_xlim(0,55);b.set_xticks([0,10,20,30,40,50]);b.set_xlabel('Parent-weighted share (%)')
b.set_title('(B) Joint score coverage',loc='left',pad=11);b.grid(axis='x',alpha=.25)
fig.legend(handles=[Line2D([0],[0],color=blue,lw=3,label='Outer layers'),Line2D([0],[0],color=orange,lw=3,label='Middle layers')],loc='lower right',bbox_to_anchor=(.98,.015),frameon=False,fontsize=8,ncol=2)
fig.subplots_adjust(left=.205,right=.98,bottom=.20,top=.91,wspace=.72)
fig.savefig(dest/'Figure4_Robustness_and_Joint_Coverage.pdf',bbox_inches='tight')
fig.savefig(dest/'Figure4_Robustness_and_Joint_Coverage.tif',dpi=600,bbox_inches='tight',pil_kwargs={'compression':'tiff_lzw'})
fig.savefig(dest/'Figure4_Robustness_and_Joint_Coverage.png',dpi=170,bbox_inches='tight')
