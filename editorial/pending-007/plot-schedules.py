from pathlib import Path
import os,runpy,json,re
os.environ['MPLCONFIGDIR']='/tmp/aiwiki-mpl-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
R=Path(__file__).resolve().parents[2]
configs={
'learning-rate-schedules': [('Constant','固定','constant'),('Step','阶梯','step'),('Exponential','指数','exponential'),('Inverse time','逆时间','inverse')],
'warmup':[('Positive start','正起点','linear'),('Zero start','零起点','zero-start'),('Constant warmup','常数预热','constant'),('No warmup','不预热','none')],
'cosine-annealing':[('Clamp','保持最小值','clamp'),('Restart','重启相位','restart'),('Raw continuation','原式延拓','raw')],
'cyclical-learning-rates':[('Triangular','三角循环','triangular'),('Triangular2','振幅逐圈减半','triangular2')]}
font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=14)
axisfont=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=16)
plt.rcParams.update({'svg.hashsalt':'aiwiki-007-schedules-20260906','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic,series in configs.items():
 m=runpy.run_path(str(Path(__file__).parent/topic/'example.py'));n=11 if topic=='cyclical-learning-rates' else 9;x=list(range(n));records=[]
 for en,zh,mode in series:
  if topic=='learning-rate-schedules':y=[m['rate_at'](t,kind=mode) for t in x]
  elif topic=='warmup':y=[m['warm_rate'](t,mode=mode) for t in x]
  else:y=[m['rate_at'](t,mode=mode) for t in x]
  records.append(dict(label=dict(en=en,zh=zh),mode=mode,x=x,y=[str(v) for v in y]))
 out=R/'public/examples/optimizer-schedules'/topic;out.mkdir(parents=True,exist_ok=True);(out/'samples.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
 for lang in ('en','zh'):
  fig,ax=plt.subplots(figsize=(7,5),layout='constrained');ax.set_facecolor('white');fig.patch.set_facecolor('white')
  for k,row in enumerate(records):
   y=[float(m['rate_at'](t,kind=row['mode'])) if topic=='learning-rate-schedules' else float(m['warm_rate'](t,mode=row['mode'])) if topic=='warmup' else float(m['rate_at'](t,mode=row['mode'])) for t in x]
   ax.plot(x,y,marker='o',markersize=4,linewidth=2,linestyle=['-','--',':','-.'][k],color=['#2563eb','#0f766e','#b45309','#7c3aed'][k],label=row['label'][lang])
  ax.set_xlabel('Optimizer update index' if lang=='en' else '优化器更新索引',fontproperties=axisfont)
  ax.set_ylabel('Scheduled learning rate' if lang=='en' else '调度学习率',fontproperties=axisfont)
  ax.set_xticks([0,2,4,6,8,10] if n==11 else [0,2,4,6,8]);ax.set_ylim(bottom=0);ax.grid(color='#e5eaf2');ax.set_axisbelow(True)
  ax.legend(prop=font,loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2,frameon=False)
  fig.savefig(out/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-007-'+topic+'-'+lang+'.png',dpi=110);plt.close(fig)

print('Regenerated eight SVG schedule charts.')
