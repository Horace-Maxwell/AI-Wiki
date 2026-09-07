"""Regenerate the original geometry illustration from the frozen executed example."""
from pathlib import Path
import json,os
os.environ.setdefault('MPLCONFIGDIR','/tmp/aiwiki-mpl-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
R=Path(__file__).resolve().parents[2]
N={'__name__':'plot_source'}
exec((Path(__file__).parent/'representation-geometry/example.py').read_text(),N)
X=N['X'];maps=[X,X@N['Q'],X@N['STRETCH']]
D=R/'public/examples/representation-geometry';D.mkdir(parents=True,exist_ok=True)
data={k:{'coordinates':v.tolist(),'cka':float(N['cka'](X,v)),'squaredDistances':N['distances'](v).tolist()} for k,v in zip(['original','rotation','stretch'],maps)}
(D/'samples.json').write_text(json.dumps(data,indent=2)+'\n')
font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
plt.rcParams.update({'svg.fonttype':'path','svg.hashsalt':'aiwiki-geometry-008c','font.size':11})
for lang in ('en','zh'):
 fig,axes=plt.subplots(3,1,figsize=(4.2,6.7),dpi=100,layout='constrained')
 titles=['Original coordinates','Rotation: CKA = 1','Stretch: CKA = 0.934175'] if lang=='en' else ['原始坐标','旋转：CKA = 1','拉伸：CKA = 0.934175']
 for ax,coords,title in zip(axes,maps,titles):
  ax.scatter(coords[:,0],coords[:,1],c=range(6),cmap='viridis',s=48,zorder=3)
  for i,(x,y) in enumerate(coords):ax.annotate(str(i+1),(x,y),xytext=(5,-9) if i==2 else (5,7),va='top' if i==2 else 'bottom',textcoords='offset points',fontsize=10)
  ax.set_title(title,fontproperties=font,fontsize=13,loc='left',pad=12)
  ax.axhline(0,color='#cbd5e1',linewidth=.8);ax.axvline(0,color='#cbd5e1',linewidth=.8)
  ax.set_aspect('equal',adjustable='datalim');ax.margins(.23);ax.grid(alpha=.15)
  ax.spines[['top','right']].set_visible(False)
 fig.savefig(D/(lang+'.svg'),metadata={'Date':None});plt.close(fig)
print('Two original SVGs and their computed coordinates, distances and CKA values saved.')
