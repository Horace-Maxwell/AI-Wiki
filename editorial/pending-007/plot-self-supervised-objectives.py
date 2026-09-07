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
plt.rcParams.update({'svg.hashsalt':'aiwiki-007f-20260907','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic in ('denoising-autoencoders','infonce','barlow-twins'):
 m=runpy.run_path(str(DRAFT/topic/'example.py'))
 if topic=='denoising-autoencoders':
  noise=np.linspace(0,2,41);records=dict(noise=noise.tolist(),shrinkage=[np.linalg.eigvalsh(m['optimum'](v)).tolist() for v in noise],identityError=[m['objective'](np.eye(2),v)[0] for v in noise],optimalError=[m['objective'](m['optimum'](v),v)[0] for v in noise])
 elif topic=='infonce':records=dict(candidates=[1,2,4,8,16,32,64],bounds=[m['exact_binary_bound'](k)[1] for k in [1,2,4,8,16,32,64]],trueMI=float(np.log(2)))
 else:
  a,b=m['views']();w=np.array([[1.,.3,0],[.1,1,.2],[.3,-.1,1]]);start=m['loss_gradient'](a@w,b@w)
  for _ in range(400):loss,ga,gb,c=m['loss_gradient'](a@w,b@w);w-=.1*(a.T@ga+b.T@gb)
  end=m['loss_gradient'](a@w,b@w);records=dict(initial=start[3].tolist(),final=end[3].tolist(),losses=[start[0],end[0]])
 out=R/'public/examples/self-supervised-objectives'/topic;out.mkdir(parents=True,exist_ok=True);(out/'samples.json').write_text(json.dumps(records,indent=2)+'\n')
 for lang in ('en','zh'):
  en=lang=='en';height=500
  if topic=='denoising-autoencoders':
   fig,ax=plt.subplots(figsize=(7,5),layout='constrained');shrink=np.array(records['shrinkage'])
   for i,label in enumerate(['Signal variance 0.2','Signal variance 1.8'] if en else ['信号方差0.2','信号方差1.8']):ax.plot(records['noise'],shrink[:,i],label=label,color=['#b45309','#2563eb'][i],linewidth=2)
   ax.set_ylim(0,1.05);ax.set_xlabel('Noise variance ν' if en else '噪声方差ν',fontproperties=axisfont);ax.set_ylabel('Retained directional scale' if en else '保留的方向尺度',fontproperties=axisfont);ax.legend(prop=font,frameon=False);ax.grid(color='#e5eaf2');caption='Closed-form optimal denoising scales computed from the article covariance. At equal noise variance, the weaker signal direction is shrunk more. ν denotes variance, not standard deviation; the curves are not measured image quality.' if en else '由正文协方差计算的闭式最优去噪尺度。相同噪声方差下，较弱信号方向收缩更多。ν表示方差，不是标准差；曲线不表示图像质量实测。'
  elif topic=='infonce':
   fig,ax=plt.subplots(figsize=(7,5),layout='constrained');ax.plot(records['candidates'],records['bounds'],marker='o',color='#2563eb',label='Exact InfoNCE bound' if en else '精确InfoNCE下界');ax.axhline(records['trueMI'],color='#b45309',ls='--',label='True MI = log 2' if en else '真实MI = log 2');ax.set_xscale('log',base=2);ax.set_xticks(records['candidates'],[str(k) for k in records['candidates']]);ax.set_ylim(0,.78);ax.set_xlabel('All candidates K, including positive' if en else '含正样本的全部候选数K',fontproperties=axisfont);ax.set_ylabel('Information (nats)' if en else '信息量(纳特)',fontproperties=axisfont);ax.legend(prop=font,frameon=False,loc='lower right');ax.grid(color='#e5eaf2');caption='Exact binomial expectation for a uniform shared bit, with independent marginal negatives and the Bayes critic. Lines connect evaluated candidate counts. This is an expectation under stated sampling assumptions, not a single-minibatch MI estimate.' if en else '均匀共享比特、独立边缘负抽样、Bayes评分器下的精确二项期望。连线连接计算过的候选数。这是明确抽样假设下的期望，不是单批MI估计。'
  else:
   fig,axes=plt.subplots(1,2,figsize=(7,4.5),layout='constrained');height=450
   for ax,key,label in zip(axes,['initial','final'],['Before training','After 400 steps'] if en else ['训练前','400步后']):
    matrix=np.array(records[key]);ax.imshow(matrix,cmap='coolwarm',vmin=-1,vmax=1);ax.set_xticks([0,1,2],['1','2','3']);ax.set_yticks([0,1,2],['1','2','3']);ax.set_xlabel('View B feature' if en else '视图B特征',fontproperties=font);ax.set_ylabel('View A feature' if en else '视图A特征',fontproperties=font);ax.set_title(label,fontproperties=axisfont)
    for i in range(3):
     for j in range(3):ax.text(j,i,f'{matrix[i,j]:.3f}',ha='center',va='center',color='white' if abs(matrix[i,j])>.7 else '#0f172a',fontsize=12)
   caption='Actual cross-correlations before and after training the shared linear map. Both panels use the same −1 to +1 color scale. The final matrix is near identity, not exactly identity; epsilon stabilization and finite optimization remain.' if en else '共享线性映射训练前后的实际交叉相关，两图共用−1至+1色阶。最终矩阵接近而非精确等于单位阵，仍有epsilon稳定项和有限优化误差。'
  fig.patch.set_facecolor('white');fig.savefig(out/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-007f-'+topic+'-'+lang+'.png',dpi=110);plt.close(fig)

print('Regenerated six self-supervised objective charts.')
