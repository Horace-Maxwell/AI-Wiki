"""Original figure from the article's computed attention mask, not a paper image.

Python3.12 / NumPy1.26.4 / Matplotlib3.9.1. Default reads formal English MDX;
--article may point to a draft while authoring. No external images or data.
"""
from pathlib import Path
import argparse,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser()
parser.add_argument('--article',type=Path,default=ROOT/'src/content/articles/en/swin-transformer.mdx')
parser.add_argument('--output',type=Path,default=ROOT/'public/examples/vision/swin-window-neighbors.svg')
args=parser.parse_args()
code=re.search(r'```python\n(.*?)\n```',args.article.read_text(),re.S)[1]
ns={'__name__':'figure_example'};exec(code,ns)
ids=np.arange(64).reshape(8,8,1);query=27;source=36
fig,axes=plt.subplots(2,1,figsize=(4.4,8.1),layout='constrained')
for ax,shift,label in zip(axes,(0,2),('A','B')):
    packed=ns['partition'](np.roll(ids,(-shift,-shift),axis=(0,1)),4)[:,:,0].astype(int)
    window,row=np.argwhere(packed==query)[0]
    selected=packed[window,ns['shifted_mask'](8,8,4,shift)[window,row]]
    expected=[r*8+c for r in range(shift,shift+4) for c in range(shift,shift+4)]
    assert sorted(selected.tolist())==expected
    assert (source in selected)==bool(shift)
    for r in range(8):
        for c in range(8):
            idx=r*8+c;color='#dbeafe' if idx in selected else '#f8fafc'
            if idx==query:color='#2563eb'
            if idx==source:color='#fbbf24'
            ax.add_patch(Rectangle((c,r),1,1,facecolor=color,edgecolor='#cbd5e1',linewidth=.7))
            if idx in (query,source):ax.text(c+.5,r+.5,'Q' if idx==query else 'S',ha='center',va='center',fontsize=13,weight='bold',color='white' if idx==query else '#0f172a')
    ax.add_patch(Rectangle((shift,shift),4,4,facecolor='none',edgecolor='#2563eb',linewidth=2))
    ax.set(xlim=(0,8),ylim=(8,0),aspect='equal')
    ax.set_xticks(np.arange(8)+.5,labels=range(8));ax.set_yticks(np.arange(8)+.5,labels=range(8))
    ax.tick_params(length=0,labelsize=11)
    ax.set_title(label,loc='left',fontsize=14,pad=12,color='#0f172a',weight='bold')
    ax.set_xlabel('Q (3,3)    S (4,4)',fontsize=12,color='#334155',labelpad=10)
    for spine in ax.spines.values():spine.set_visible(False)
args.output.parent.mkdir(parents=True,exist_ok=True)
fig.savefig(args.output,metadata={'Date':None,'Creator':'AI Wiki original computed mask illustration'})
fig.savefig('/tmp/aiwiki-swin-window-neighbors.png',dpi=160)
print('Q(3,3):16 permitted neighbors in each panel; S(4,4) excluded in A, included in B.')
