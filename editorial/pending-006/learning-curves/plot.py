from pathlib import Path
import os,runpy,json
os.environ['MPLCONFIGDIR']='/tmp/aiwiki-mpl-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from math import sqrt
R=Path(__file__).resolve().parents[3];out=R/'public/examples/learning-curves';out.mkdir(parents=True,exist_ok=True)
m=runpy.run_path(str(Path(__file__).with_name('example.py')));rows=m['curve']((-3,-2,-1,0,0,1,2,3),(1,2,4,6))
(out/'scores.json').write_text(json.dumps([dict(n=n,splits=count,train=str(tr),validation=str(va),variance=str(var)) for n,count,tr,va,var in rows],indent=2)+'\n')
font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=16)
plt.rcParams.update({'svg.hashsalt':'aiwiki-learning-curves-20260906','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for lang,labels in {'en':['Training size','Mean squared error','Training mean','Validation mean','Validation split SD'], 'zh':['训练样本量','均方误差','训练平均','验证平均','验证划分标准差']}.items():
 fig,ax=plt.subplots(figsize=(7,4.5),layout='constrained');fig.patch.set_facecolor('#ffffff');ax.set_facecolor('#ffffff')
 n=[r[0] for r in rows];tr=[float(r[2]) for r in rows];va=[float(r[3]) for r in rows];sd=[sqrt(float(r[4])) for r in rows]
 ax.fill_between(n,[a-b for a,b in zip(va,sd)],[a+b for a,b in zip(va,sd)],color='#2563eb',alpha=.10,label=labels[4])
 ax.plot(n,tr,'o-',color='#0f766e',linewidth=2,label=labels[2]);ax.plot(n,va,'o-',color='#2563eb',linewidth=2,label=labels[3])
 ax.set_xticks(n);ax.set_ylim(0,13);ax.set_yticks([0,4,8,12]);ax.grid(axis='y',color='#e5eaf2');ax.set_axisbelow(True)
 ax.set_xlabel(labels[0],fontproperties=font);ax.set_ylabel(labels[1],fontproperties=font)
 ax.legend(prop=font,frameon=False,loc='upper right')
 fig.savefig(out/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-learning-curve-'+lang+'.png',dpi=120);plt.close(fig)
