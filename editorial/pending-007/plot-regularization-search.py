from pathlib import Path
import os,runpy,json,re
os.environ['MPLCONFIGDIR']='/tmp/aiwiki-mpl-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np
R=Path(__file__).resolve().parents[2];DRAFT=Path(__file__).resolve().parent
font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=14)
axisfont=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=16)
plt.rcParams.update({'svg.hashsalt':'aiwiki-007c-regularization-20260906','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic in ('cutmix','double-descent','loss-landscapes'):
 m=runpy.run_path(str(DRAFT/topic/'example.py'))
 if topic=='cutmix':
  a,b=np.ones((4,4,1)),np.zeros((4,4,1));out,q,lam,box=m['cutmix'](a,b,[1,0],[0,1],(-1,-1,2,2));records=dict(images=[a[:,:,0].tolist(),b[:,:,0].tolist(),out[:,:,0].tolist()],target=q.tolist(),coefficient=lam,clippedBox=box)
 elif topic=='double-descent':records=m['experiment']()
 else:
  axis=np.linspace(-.1,.1,41);records=dict(axis=axis.tolist(),curves=[dict(point=p,absolute=[m['loss'](np.array(p)+[0,float(t)]) for t in axis],relative=[m['loss'](np.array(p)+[0,float(t)*abs(p[1])]) for t in axis]) for p in ([1.,1.],[10.,.1])])
 outdir=R/'public/examples/regularization-and-search'/topic;outdir.mkdir(parents=True,exist_ok=True);(outdir/'samples.json').write_text(json.dumps(records,indent=2)+'\n')
 for lang in ('en','zh'):
  en=lang=='en'
  if topic=='cutmix':
   fig,axes=plt.subplots(1,3,figsize=(7,4),layout='constrained')
   for ax,values,label in zip(axes,records['images'],['Image A','Image B','CutMix'] if en else ['图A','图B','替换后']):
    ax.imshow(values,cmap='Blues',vmin=0,vmax=1,interpolation='nearest');ax.set_title(label,fontproperties=axisfont);ax.set_xticks(np.arange(-.5,4,1),minor=True);ax.set_yticks(np.arange(-.5,4,1),minor=True);ax.grid(which='minor',color='#94a3b8',linewidth=.8);ax.tick_params(which='both',left=False,bottom=False,labelleft=False,labelbottom=False)
   axes[2].set_xlabel('Target: (0.75, 0.25)' if en else '目标：(0.75，0.25)',fontproperties=font)
   caption=('Computed 4×4 images: the clipped top-left 2×2 region comes from B. Four of sixteen spatial positions are replaced; color encodes pixel value, not class probability.' if en else '计算得到的4×4图像：裁剪后的左上2×2区域来自B，替换16个空间位置中的4个。颜色表示像素值，不表示类别概率。');height=400
  elif topic=='double-descent':
   fig,ax=plt.subplots(figsize=(7,5),layout='constrained');x=[r['width'] for r in records];q=np.array([r['quartiles'] for r in records]);ax.fill_between(x,q[:,0],q[:,2],color='#bfdbfe',alpha=.8,label='Middle 50% of designs' if en else '设计风险的中间50%');ax.plot(x,q[:,1],color='#2563eb',marker='o',markersize=4,label='Median conditional risk' if en else '条件风险中位数');ax.axhline(1,color='#b45309',linestyle='--',label='Zero predictor: risk 1' if en else '零预测器：风险1');ax.axvline(12,color='#94a3b8',linestyle=':',linewidth=1);ax.set_yscale('log');ax.set_xticks([1,4,12,24,48]);ax.set_xlabel('Visible feature count p' if en else '可见特征数p',fontproperties=axisfont);ax.set_ylabel('Noise-free-function prediction risk' if en else '预测无噪函数的风险',fontproperties=axisfont);ax.grid(axis='y',color='#e5eaf2');ax.set_axisbelow(True);ax.legend(prop=font,loc='lower center',bbox_to_anchor=(.5,1.01),frameon=False,ncol=1)
   caption=('Computed from 128 Gaussian designs at each sampled width. The band is an interquartile range, not a confidence interval. The vertical axis is logarithmic; lines connect sampled widths as a reading aid.' if en else '每个采样宽度计算128个高斯设计。阴影是四分位范围，不是置信区间。纵轴为对数刻度，连线只辅助阅读离散宽度。');height=500
  else:
   fig,axes=plt.subplots(2,1,figsize=(7,6),layout='constrained')
   for ax,key,label in zip(axes,('absolute','relative'),['Absolute displacement of b','Relative displacement of b'] if en else ['b的绝对位移','b的相对位移']):
    for i,row in enumerate(records['curves']):
     ax.plot(records['axis'],row[key],label=str(tuple(row['point'])),color=['#2563eb','#b45309'][i],linestyle=['-','--'][i],linewidth=2)
    ax.set_xlabel(label,fontproperties=axisfont);ax.set_ylabel('Loss' if en else '损失',fontproperties=axisfont);ax.grid(color='#e5eaf2');ax.set_axisbelow(True);ax.set_xticks([-.1,0,.1]);ax.set_ylim(bottom=0)
   axes[0].legend(prop=font,loc='lower center',bbox_to_anchor=(.5,1.01),frameon=False,ncol=2)
   caption=('Both parameter pairs predict the same function. Absolute coordinate perturbations give different profiles; relative perturbations overlap. The two panels use different vertical scales, labeled in loss units.' if en else '两组参数预测相同函数。绝对坐标扰动的曲线不同，相对扰动则重合。上下图纵轴范围不同，均明确标为损失。');height=600
  fig.patch.set_facecolor('white');fig.savefig(outdir/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-007c-'+topic+'-'+lang+'.png',dpi=110);plt.close(fig)

print('Regenerated six regularization and search SVG charts.')
