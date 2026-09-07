from pathlib import Path
import os,runpy,json,re
os.environ['MPLCONFIGDIR']='/tmp/aiwiki-mpl-cache'
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
R=Path(__file__).resolve().parents[2]
DRAFT=Path(__file__).resolve().parent
font=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=14)
axisfont=FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf',size=16)
plt.rcParams.update({'svg.hashsalt':'aiwiki-007b-training-20260906','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic in ('gradient-accumulation','activation-checkpointing','curriculum-learning'):
 m=runpy.run_path(str(DRAFT/topic/'example.py'))
 if topic=='gradient-accumulation':
  x,y,a,t=m['data']();correct,wrong=m['accumulate'](x,y,a,t,[1,2,3]);records=dict(full=m['full'](x,y,a,t)[1].tolist(),accumulated=correct.tolist(),wrong=wrong.tolist(),masses=[1,1,4])
 elif topic=='activation-checkpointing':
  records={str(b):dict(forward=m['evaluate']([.9]*16,[.02]*16,block=b)[4],slots=m['evaluate']([.9]*16,[.02]*16,block=b)[5]) for b in (None,4)}
 else:
  records={name:[float(r[2]-m['F'](9,40)) for r in m['train'](s)[0]] for name,s in [('curriculum',m['SCHEDULE']),('control',[m['F'](1)]*12)]}
 out=R/'public/examples/training-workflows'/topic;out.mkdir(parents=True,exist_ok=True);(out/'samples.json').write_text(json.dumps(records,indent=2)+'\n')
 for lang in ('en','zh'):
  en=lang=='en';fig,ax=plt.subplots(figsize=(7,5),layout='constrained');fig.patch.set_facecolor('white');ax.set_axisbelow(True);ax.grid(axis='y',color='#e5eaf2')
  if topic=='gradient-accumulation':
   import numpy as np
   positions=np.arange(2)
   for i,(key,label,color) in enumerate([('full','Full batch' if en else '整批','#2563eb'),('accumulated','Weighted accumulation' if en else '按质量累积','#0f766e'),('wrong','Wrong equal means' if en else '错误等权平均','#b45309')]):
    ax.bar(positions+(i-1)*.24,records[key],.22,label=label,color=color)
   ax.set_xticks(positions,['Slope' if en else '斜率','Intercept' if en else '截距'],fontproperties=font);ax.set_ylabel('Gradient' if en else '梯度',fontproperties=axisfont);ax.axhline(0,color='#64748b',linewidth=.8)
   caption=('Computed gradients for the same six weighted rows. Group masses are 1, 1 and 4; all methods include the regularizer once.' if en else '同六行加权数据的计算结果。各组质量为1、1、4；三种计算均只加一次正则梯度。')
  elif topic=='activation-checkpointing':
   import numpy as np
   positions=np.arange(2)
   for i,(key,label,color) in enumerate([('None','Full storage' if en else '完整保存','#2563eb'),('4','Block length 4' if en else '块长4','#0f766e')]):
    vals=[records[key]['slots'],records[key]['forward']];bars=ax.bar(positions+(i-.5)*.3,vals,.28,label=label,color=color);ax.bar_label(bars,padding=4,fontsize=15)
   ax.set_xticks(positions,['Activation slots' if en else '激活槽位','Forward calls' if en else '前向调用'],fontproperties=font);ax.set_ylim(0,38);ax.set_ylabel('Count' if en else '数量',fontproperties=axisfont)
   caption=('Measured logical counts in the scalar program: activation references and forward calls are separate units. Slots are not bytes; both methods also perform 16 backward layer calculations.' if en else '标量程序统计的逻辑数量：激活引用与前向调用是不同单位。槽位不是字节；两者另有16次层反向计算。')
  else:
   for key,label,color,style in [('curriculum','Curriculum' if en else '课程','#b45309','-'),('control','Full data from start' if en else '从头使用完整数据','#2563eb','--')]:
    ax.semilogy(range(1,13),[v if v > 0 else float('nan') for v in records[key]],marker='o',markersize=4,color=color,linestyle=style,label=label)
   ax.text(.02,.04,'Curriculum step 1: zero (off log axis)' if en else '课程第1步恰为零，不在对数轴绘制',transform=ax.transAxes,fontproperties=font,color='#92400e')
   ax.set_xlabel('Optimizer updates' if en else '优化器更新次数',fontproperties=axisfont);ax.set_ylabel('Target loss minus optimum' if en else '最终目标损失减最小值',fontproperties=axisfont);ax.set_xticks([1,4,8,12])
   caption=('Exact-rational trajectories converted to floats for plotting. The vertical axis is logarithmic and uses the same final objective at every step. Curriculum step 1 reaches zero excess and is omitted from the log axis. Later easy-only updates leave that optimum; the final result is worse than the equal-budget control.' if en else '精确有理数轨迹转浮点作图。纵轴为对数刻度，每步使用相同最终目标。课程第1步超额损失为零，不在对数轴绘制；后续只练容易样本反而离开最优点，最终结果差于等预算对照。')
  ax.legend(prop=font,loc='lower center',bbox_to_anchor=(.5,1.01),frameon=False,ncol=1 if topic=='gradient-accumulation' else 2)
  fig.savefig(out/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-007b-'+topic+'-'+lang+'.png',dpi=110);plt.close(fig)

print('Regenerated six training-workflow SVG charts.')
