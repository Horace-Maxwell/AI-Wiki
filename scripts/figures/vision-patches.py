"""Original teaching figure; Python 3.12, NumPy 1.26.4, Matplotlib 3.9.1.
Run from any directory. No external image/data inputs; never rewrites article text.
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
matplotlib.rcParams.update({'svg.hashsalt':'aiwiki-vision-patches-v1','font.family':'DejaVu Sans'})
r=Path(__file__).resolve().parents[2]
flat=np.ones((5,5));edge=np.zeros((5,5));edge[:,2:]=1
corner=np.zeros((5,5));corner[2:,2:]=1
fig,axes=plt.subplots(1,3,figsize=(9,3.1),layout='constrained')
for ax,a,label,response in zip(axes,[flat,edge,corner],['A','B','C'],['0','−0.09','0.7775']):
 ax.imshow(a,cmap='gray',vmin=0,vmax=1,interpolation='nearest')
 ax.set_xticks(np.arange(-.5,5,1),minor=True);ax.set_yticks(np.arange(-.5,5,1),minor=True)
 ax.grid(which='minor',color='#b8c7d5',linewidth=.6);ax.tick_params(which='both',bottom=False,left=False,labelbottom=False,labelleft=False)
 ax.add_patch(plt.Rectangle((1.5,1.5),1,1,fill=False,edgecolor='#1767c0',linewidth=3))
 ax.set_title(label,fontsize=26,color='#163452');ax.set_xlabel('R = '+response,fontsize=24,color='#163452')
 for spine in ax.spines.values():spine.set_visible(False)
fig.savefig(r/'public/examples/vision/patch-responses.svg',metadata={'Date':None,'Creator':'AI Wiki original teaching figure'})
fig.savefig('/tmp/aiwiki-vision-patches.png',dpi=150)
