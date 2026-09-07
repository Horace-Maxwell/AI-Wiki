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
plt.rcParams.update({'svg.hashsalt':'aiwiki-008a-20260907','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic in ('dino','masked-autoencoders','disentanglement'):
 m=runpy.run_path(str(DRAFT/topic/'example.py'))
 if topic=='dino':
  s=m['initial']();t=s.copy();c=np.zeros(3);before=m['targets'](t,c)[0]
  for _ in range(150):s,t,c,_=m['step'](s,t,c)
  records=dict(initial=before.tolist(),final=m['targets'](t,c)[0].tolist(),center=c.tolist(),steps=150,scope='First global crop; learned output units, not labeled semantic classes.')
 elif topic=='masked-autoencoders':
  t,_,_=m['train']();original=np.array([.5,-.6])+np.array([[-.3,.1],[-.1,-.1],[.1,.2],[.3,-.2]]);raw=m['predict'](original,[2],t);filled=raw.copy();filled[2]=original[2];masked=original.copy();masked[[0,1,3]]=np.nan;records=dict(original=original.tolist(),rawDecoder=raw.tolist(),filled=filled.tolist(),visible=[2],scope='Observed pixels retained at visible patch 2; hidden targets never passed to encoder.')
 else:
  ji=m['jacobian'](.6);jm=m['MIX'].T@ji;records=dict(initial=ji.tolist(),mixed=jm.tolist(),angle=.6,wrongBlockEnergy=[float(np.sum(j[1:,0]**2)+j[0,1]**2) for j in (ji,jm)],scope='Prespecified-coordinate-block alignment only; transported factor subspaces may remain group-disentangled.')
 out=R/'public/examples/representation-methods'/topic;out.mkdir(parents=True,exist_ok=True);(out/'samples.json').write_text(json.dumps(records,indent=2)+'\n')
 for lang in ('en','zh'):
  en=lang=='en';fig,axes=plt.subplots(1,2 if topic!='masked-autoencoders' else 3,figsize=(7,4.8),layout='constrained')
  if topic=='dino':
   for ax,key,label in zip(axes,['initial','final'],['Initial teacher','After 150 steps'] if en else ['初始教师','150步后']):
    a=np.array(records[key]);ax.imshow(a,cmap='Blues',vmin=0,vmax=1);ax.set_title(label,fontproperties=font);ax.set_xticks(range(3),['1','2','3']);ax.set_yticks(range(3),['1','2','3']);ax.set_xlabel('Output unit' if en else '输出单元',fontproperties=font);ax.set_ylabel('Example' if en else '样本',fontproperties=font)
    for i,j in np.ndindex(a.shape):ax.text(j,i,f'{a[i,j]:.2f}',ha='center',va='center',color='white' if a[i,j]>.55 else '#0f172a',fontsize=13)
   caption='Computed teacher probabilities for the first global crop, sharing a 0–1 color scale. Output units are learned coordinates, not supplied semantic classes. Individual outputs sharpen in this small training run.' if en else '第一个全局视图的教师概率实算值，共用0至1色阶。输出单元是学习坐标，不是预先给定的语义类别；本次小型训练使单样本输出变尖锐。'
  elif topic=='masked-autoencoders':
   cmap=plt.get_cmap('viridis').copy();cmap.set_bad('#d1d5db')
   for ax,a,label in zip(axes,[original,masked,filled],['Observed image','Visible input','Filled result'] if en else ['原始图像','可见输入','填补结果']):
    # Four horizontal two-pixel patches form a 4-row, 2-column image.
    ax.imshow(a,cmap=cmap,vmin=-.8,vmax=1);ax.set_title(label,fontproperties=font);ax.set_xticks([0,1],['0','1']);ax.set_yticks(range(4),['0','1','2','3']);ax.set_xlabel('Pixel' if en else '像素',fontproperties=font);ax.set_ylabel('Patch ID' if en else '图块编号',fontproperties=font)
    for i,j in np.ndindex(a.shape):
     if np.isfinite(a[i,j]):ax.text(j,i,f'{a[i,j]:.2f}',ha='center',va='center',fontsize=12,color='white' if a[i,j]<.35 else '#0f172a')
   caption='Four two-pixel patches, with only patch 2 visible. Gray marks hidden input, not zero-valued pixels. The filled result keeps the observed visible pixels and predicts only hidden patches; all panels share the same −0.8 to 1 color scale.' if en else '四个双像素图块，仅图块2可见。灰色表示隐藏输入，不表示像素值为零。填补结果保留实际可见像素，仅预测隐藏图块；三图共用−0.8至1色阶。'
  else:
   for ax,key,label in zip(axes,['initial','mixed'],['Original coordinates','Mixed coordinates'] if en else ['原始坐标','混合坐标']):
    a=np.array(records[key]);ax.imshow(a,cmap='coolwarm',vmin=-1,vmax=1);ax.set_title(label,fontproperties=font);ax.set_xticks([0,1],['b','θ']);ax.set_yticks([0,1,2],['1','2','3']);ax.set_xlabel('Changed factor' if en else '改变的因素',fontproperties=font);ax.set_ylabel('Code coordinate' if en else '表示坐标',fontproperties=font)
    for i,j in np.ndindex(a.shape):ax.text(j,i,f'{a[i,j]:.2f}',ha='center',va='center',color='white' if abs(a[i,j])>.7 else '#0f172a',fontsize=13)
   caption='Intervention Jacobians at angle 0.6, on a shared −1 to 1 scale. This compares alignment with declared coordinate blocks. An invertible mixing transports factor subspaces, so the right panel does not prove that group-based disentanglement was destroyed.' if en else '角度0.6处的干预雅可比，共用−1至1色阶。此图比较与指定坐标块的对齐；可逆混合会变换因素子空间，右图不能证明基于群的解耦已被破坏。'
  fig.savefig(out/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-008a-'+topic+'-'+lang+'.png',dpi=110);plt.close(fig)

print('Regenerated six representation-method charts.')
