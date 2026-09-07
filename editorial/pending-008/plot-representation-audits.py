from pathlib import Path
import os,runpy,json,re
os.environ['MPLCONFIGDIR']='/tmp/aiwiki-mpl-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import numpy as np
R=Path(__file__).resolve().parents[2];DRAFT=Path(__file__).resolve().parent;font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=14);axisfont=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=16)
plt.rcParams.update({'svg.hashsalt':'aiwiki-008b-20260907','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic in ('representation-collapse','pseudo-labeling','consistency-regularization'):
 m=runpy.run_path(str(DRAFT/topic/'example.py'))
 if topic=='representation-collapse':
  a,b=m['views']();cases=[a,a[:,0,None]*np.array([1.,2.,-1.]),a*np.array([1.,1e-4,1e-8]),np.ones_like(a)];ds=[m['diagnostics'](x) for x in cases];records=dict(eigenvalues=[d['eigenvalues'].tolist() for d in ds],participation=[d['participation'] for d in ds],variance=[float(d['variances'].sum()) for d in ds])
 elif topic=='pseudo-labeling':
  thresholds=[.5,.8,.9,.95,.99];w=m['initial']();truth=m['WEAK'][:,0]>0;records=dict(thresholds=thresholds,coverage=[],precision=[])
  for threshold in thresholds:
   q,mask,p=m['pseudo_targets'](w,threshold);records['coverage'].append(float(mask.mean()));records['precision'].append(None if not mask.any() else float(np.mean(q[mask]==truth[mask])))
 else:
  configs=[([0.,0.],0.),([.01,1.],1.),([1.,.01],1.)];weights=[m['solve'](v,k) for v,k in configs];records=dict(variances=[v for v,k in configs],strengths=[k for v,k in configs],weights=[w.tolist() for w in weights],testMSE=[float(np.mean((m['TEST']@w-m['Y'])**2)) for w in weights])
 out=R/'public/examples/representation-audits'/topic;out.mkdir(parents=True,exist_ok=True);(out/'samples.json').write_text(json.dumps(records,indent=2)+'\n')
 for lang in ('en','zh'):
  en=lang=='en';fig,ax=plt.subplots(figsize=(4.2,4.8),layout='constrained')
  if topic=='representation-collapse':
   eig=np.array(records['eigenvalues']);sums=eig.sum(axis=1,keepdims=True);shares=np.divide(eig,sums,out=np.zeros_like(eig),where=sums>0);left=np.zeros(4)
   for j,color in enumerate(['#2563eb','#06b6d4','#f59e0b']):ax.barh(np.arange(4),shares[:,j],left=left,color=color,label=('Direction ' if en else '方向')+str(j+1));left+=shares[:,j]
   ax.set_yticks(range(4),['Full (r=3)','One factor (r=1)','Anisotropic (r≈1)','Constant (r=0)'] if en else ['完整 (r=3)','单因素 (r=1)','各向异性 (r≈1)','常数 (r=0)'],fontproperties=font);ax.invert_yaxis();ax.set_xlim(0,1.04);ax.set_xticks([0,.5,1]);ax.set_xlabel('Share of total variance' if en else '总方差占比',fontproperties=axisfont);ax.text(.05,3,'No variance' if en else '没有方差',va='center',fontproperties=font);ax.legend(prop=font,frameon=False,loc='upper center',bbox_to_anchor=(.5,-.2),ncol=1)
   caption='Covariance eigenvalue shares from the four constructed tables; r is the participation ratio. Constant features have zero total variance, so no normalized shares are plotted. A normalized spectrum hides the overall scale; read total variance separately.' if en else '四张构造表的协方差特征值占比，r为参与率。常数表示总方差为零，因此不画归一化占比。归一化谱会隐藏整体尺度，需要另外检查总方差。'
  elif topic=='pseudo-labeling':
   x=np.arange(5);ax.plot(x,records['coverage'],'o-',color='#2563eb',label='Coverage' if en else '覆盖率');precision=[np.nan if p is None else p for p in records['precision']];ax.plot(x,precision,'s--',color='#b45309',label='Audited precision' if en else '审计精度');ax.set_xticks(x,[str(t) for t in thresholds]);ax.set_ylim(-.04,1.12);ax.set_yticks([0,.5,1]);ax.set_xlabel('Listed confidence threshold' if en else '列出的置信阈值',fontproperties=axisfont);ax.set_ylabel('Fraction' if en else '比例',fontproperties=axisfont);ax.legend(prop=font,frameon=False,loc='lower left');ax.grid(color='#e5eaf2')
   caption='Accepted coverage and correctness on the fixed six-point teaching table. Threshold positions are categorical. At 0.99 nothing is accepted, so precision is undefined and no point is drawn. Audit truth is never used to create pseudo-targets.' if en else '固定六点教学表上的接受覆盖率与正确比例，阈值按类别等距排列。0.99时没有接受项，精度未定义，因此不画该点。审计真值没有参与生成伪目标。'
  else:
   values=records['testMSE'];ax.bar(range(3),values,color=['#94a3b8','#2563eb','#b45309']);ax.set_xticks(range(3),['Baseline','Nuisance\nnoise','Signal\nnoise'] if en else ['基线','扰动\n干扰','扰动\n信号'],fontproperties=font);ax.set_ylabel('Shifted-test MSE' if en else '变化后测试集MSE',fontproperties=axisfont);ax.set_ylim(0,10);ax.grid(axis='y',color='#e5eaf2');ax.set_axisbelow(True)
   for i,v in enumerate(values):ax.text(i,v+.18,f'{v:.3f}',ha='center',fontsize=14)
   caption='Exact regularized solutions tested after reversing the nuisance coordinate. The declared perturbation covariance changes the learned invariance: mainly perturbing nuisance helps this constructed shift, while mainly perturbing signal hurts. This is not an image benchmark.' if en else '精确正则化解在干扰坐标反转后的测试结果。指定扰动协方差改变学习的不变性：主要扰动干扰有助于本例变化，主要扰动信号则有害。这不是图像基准。'
  fig.savefig(out/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-008b-'+topic+'-'+lang+'.png',dpi=125);plt.close(fig)

print('Regenerated six representation-audit charts.')
