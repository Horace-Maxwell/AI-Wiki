from pathlib import Path
import os,runpy,json,re
os.environ['MPLCONFIGDIR']='/tmp/aiwiki-mpl-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np
R=Path(__file__).resolve().parents[2];DRAFT=Path(__file__).resolve().parent
font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=14);axisfont=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=16)
plt.rcParams.update({'svg.hashsalt':'aiwiki-007e-20260906','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic in ('equivariant-networks','capsule-networks','representation-learning'):
 m=runpy.run_path(str(DRAFT/topic/'example.py'))
 if topic=='equivariant-networks':
  x,h=m['example']();y,g=m['layer'](x,h);q=np.array([[0.,-1],[1,0]]);shift=np.array([3.,0]);rx=x@q.T+shift;ry,rg=m['layer'](rx,h);records=dict(original=x.tolist(),updated=y.tolist(),transformed=rx.tolist(),transformedUpdated=ry.tolist(),error=float(np.max(np.abs(ry-(y@q.T+shift)))))
 elif topic=='capsule-networks':
  v,c,trace=m['route'](m['example'](),3);records=dict(couplings=[p.tolist() for p in trace],lengths=np.linalg.norm(v,axis=1).tolist())
 else:
  x,y=m['data']();records=dict(points=x.tolist(),labels=y.tolist(),directions=[[1.,0],[0.,1]],errors=[],accuracy=[])
  for w in records['directions']:
   w=np.array(w);records['errors'].append(m['reconstruction_error'](x,w));records['accuracy'].append(m['accuracy'](x,y,w,m['probe'](x,y,w)))
 out=R/'public/examples/structure-and-representations'/topic;out.mkdir(parents=True,exist_ok=True);(out/'samples.json').write_text(json.dumps(records,indent=2)+'\n')
 for lang in ('en','zh'):
  en=lang=='en';height=500
  if topic=='equivariant-networks':
   fig,ax=plt.subplots(figsize=(7,5),layout='constrained')
   for old,new,color,label in [(records['original'],records['updated'],'#2563eb','Original' if en else '原始坐标'),(records['transformed'],records['transformedUpdated'],'#b45309','Rotate 90° + translate' if en else '旋转90°后平移')]:
    old=np.array(old);new=np.array(new);ax.scatter(old[:,0],old[:,1],s=90,facecolors='none',edgecolors=color,label=label);ax.scatter(new[:,0],new[:,1],s=25,color=color)
    for a,b in zip(old,new):ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=color,lw=1.5))
   ax.set_aspect('equal');ax.set_xlim(-.3,3.4);ax.set_ylim(-.3,2.3);ax.set_xlabel('Coordinate 1' if en else '坐标1',fontproperties=axisfont);ax.set_ylabel('Coordinate 2' if en else '坐标2',fontproperties=axisfont);ax.legend(prop=font,loc='lower center',bbox_to_anchor=(.5,1.01),frameon=False)
   caption='Computed coordinate updates: hollow circles are inputs, filled dots are outputs, and arrows use actual displacement lengths. Rotating and translating the input rotates and translates the output; the scalar features are held fixed.' if en else '实际计算的坐标更新：空心圈是输入，实心点是输出，箭头按真实位移长度绘制。输入旋转平移后，输出相应旋转平移；标量特征固定。'
  elif topic=='capsule-networks':
   fig,ax=plt.subplots(figsize=(7,5),layout='constrained');values=np.array(records['couplings'])[:,:,0]
   for i in range(3):ax.plot([1,2,3],values[:,i],marker=['o','s','^'][i],label=('Lower capsule ' if en else '低层胶囊')+str(i),color=['#2563eb','#b45309','#0f766e'][i])
   ax.set_xticks([1,2,3]);ax.set_ylim(0,1);ax.set_xlabel('Routing round' if en else '路由轮次',fontproperties=axisfont);ax.set_ylabel('Coefficient to parent 0' if en else '分给父胶囊0的系数',fontproperties=axisfont);ax.legend(prop=font,frameon=False);ax.grid(axis='y',color='#e5eaf2')
   caption='Actual routing coefficients for the three supplied lower-capsule votes. Each curve shows one row’s allocation to parent 0; its remaining mass goes to parent 1. Lines connect discrete rounds and do not imply gradient-training steps.' if en else '三个已给低层投票的实际路由系数。每条曲线是一行分给父胶囊0的份额，剩余份额给父胶囊1。连线连接离散轮次，不表示梯度训练步。'
  else:
   fig,axes=plt.subplots(1,2,figsize=(7,5),layout='constrained');labels=['PCA','Label\ndirection'] if en else ['PCA','标签方向']
   for ax,vals,label,limit in [(axes[0],records['errors'],'Reconstruction error' if en else '重建误差',10),(axes[1],[v*100 for v in records['accuracy']],'Label accuracy (%)' if en else '标签准确率(%)',110)]:
    ax.bar([0,1],vals,color=['#2563eb','#b45309'],width=.6);ax.set_xticks([0,1],labels,fontproperties=font);ax.set_ylim(0,limit);ax.set_title(label,fontproperties=axisfont)
    for i,v in enumerate(vals):ax.text(i,v+limit*.025,f'{v:g}',ha='center',fontproperties=font)
   caption='Computed on all four equally weighted factor combinations. PCA gives lower reconstruction error but loses the chosen label; the label direction reverses that tradeoff. The panels use different quantities and scales; these are diagnostic-table results, not held-out accuracy estimates.' if en else '在四种等权因素组合上计算。PCA重建误差低，却丢失所选标签；标签方向的取舍相反。两图指标与刻度不同，结果来自诊断表，不是留出准确率估计。'
  fig.patch.set_facecolor('white');fig.savefig(out/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-007e-'+topic+'-'+lang+'.png',dpi=110);plt.close(fig)

print('Regenerated six structure and representation charts.')
