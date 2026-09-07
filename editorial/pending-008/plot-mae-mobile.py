from pathlib import Path
import os,json
os.environ['MPLCONFIGDIR']='/tmp/aiwiki-mpl-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np
R=Path(__file__).resolve().parents[2];out=R/'public/examples/representation-methods/masked-autoencoders';records=json.loads((out/'samples.json').read_text());original=np.array(records['original']);filled=np.array(records['filled']);masked=original.copy();masked[[0,1,3]]=np.nan
font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=14);plt.rcParams.update({'svg.hashsalt':'aiwiki-008a-mobile-20260907','font.size':13});cmap=plt.get_cmap('viridis').copy();cmap.set_bad('#d1d5db')
for lang in ('en','zh'):
 en=lang=='en';fig,axes=plt.subplots(3,1,figsize=(3.5,10.5),layout='constrained')
 for ax,a,title in zip(axes,[original,masked,filled],['Observed image','Visible input','Filled result'] if en else ['原始图像','可见输入','填补结果']):
  ax.imshow(a,cmap=cmap,vmin=-.8,vmax=1,aspect='auto');ax.set_title(title,fontproperties=font);ax.set_xticks([0,1],['0','1']);ax.set_yticks(range(4),['0','1','2','3']);ax.set_xlabel('Pixel' if en else '像素',fontproperties=font);ax.set_ylabel('Patch ID' if en else '图块编号',fontproperties=font)
  for i,j in np.ndindex(a.shape):
   if np.isfinite(a[i,j]):ax.text(j,i,f'{a[i,j]:.2f}',ha='center',va='center',fontsize=14,color='white' if a[i,j]<.35 else '#0f172a')
 fig.savefig(out/(lang+'-mobile.svg'),metadata={'Date':None});plt.close(fig)
print('Two mobile MAE charts regenerated from the same verified numerical samples.')
