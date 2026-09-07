"""Original synthetic-data figure; NumPy 1.26.4 and Matplotlib 3.9.1.
Reads the audited article's Python example; no external data or weights.
An optional --article path supports checking an unpublished draft.
"""
from pathlib import Path
import argparse,re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

root=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--article',type=Path,default=root/'src/content/articles/en/image-classification.mdx');args=parser.parse_args()
code=re.search(r'```python\n(.*?)\n```',args.article.read_text(),re.S)[1]
m={'__name__':'figure_example'};exec(code,m)
train,labels=m['stripes']([1,2],seed=1);model=m['fit'](train,labels)
images,truth=m['stripes']([1,5],repeats=1,noise=0)
order=[0,2,1,3];images=images[order];truth=truth[order]
probability=m['probabilities'](images,model);predicted=(probability>=.5).astype(int)
assert truth.tolist()==[0,1,0,1] and predicted.tolist()==[0,1,1,0]
matplotlib.rcParams.update({'svg.hashsalt':'aiwiki-classification-shift-v1','font.family':'DejaVu Sans'})
fig,axes=plt.subplots(2,2,figsize=(6,5.8),layout='constrained')
for ax,a,y,p,yp,label in zip(axes.ravel(),images,truth,probability,predicted,'ABCD'):
 ax.imshow(a,cmap=ListedColormap(['#f5f8fd','#285cb9']),vmin=0,vmax=1,interpolation='nearest')
 ax.set_xticks(np.arange(-.5,8,1),minor=True);ax.set_yticks(np.arange(-.5,8,1),minor=True)
 ax.grid(which='minor',color='#b7c9e0',linewidth=.5);ax.tick_params(which='both',bottom=False,left=False,labelbottom=False,labelleft=False)
 ax.set_title(label+rf': $y={y},\ \hat y={yp}$',fontsize=20,color='#142f52')
 ax.set_xlabel(rf'$p_1={p:.3f}$',fontsize=18,color='#142f52')
 for spine in ax.spines.values():spine.set_visible(False)
out=root/'public/examples/vision/classification-shift.svg';out.parent.mkdir(exist_ok=True)
fig.savefig(out,metadata={'Date':None,'Creator':'AI Wiki original synthetic experiment'})
fig.savefig('/tmp/aiwiki-classification-shift.png',dpi=150)
print('Figure labels:',truth.tolist(),predicted.tolist(),probability.round(3).tolist())
