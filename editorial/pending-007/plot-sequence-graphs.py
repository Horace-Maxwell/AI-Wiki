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
plt.rcParams.update({'svg.hashsalt':'aiwiki-007d-20260906','font.size':14,'axes.spines.top':False,'axes.spines.right':False})
for topic in ('mamba','graph-neural-networks','graph-attention'):
 m=runpy.run_path(str(DRAFT/topic/'example.py'))
 if topic=='mamba':
  u=np.array([1.,0,2,-1,0,.5,0,1]);a,b,c=m['coefficients'](u);records=dict(input=u.tolist(),retention=a.tolist())
 elif topic=='graph-attention':records={str(q):[v.tolist() for v in m['score_comparison'](q,[-1,1])] for q in (-1.,1.)}
 else:
  edges=[m['cycle_edges']([list(range(6))]),m['cycle_edges']([[0,1,2],[3,4,5]])];records=dict(edges=[e.tolist() for e in edges],embeddings=[m['graph_embedding'](e).tolist() for e in edges])
 outdir=R/'public/examples/sequence-and-graphs'/topic;outdir.mkdir(parents=True,exist_ok=True);(outdir/'samples.json').write_text(json.dumps(records,indent=2)+'\n')
 for lang in ('en','zh'):
  en=lang=='en';height=500
  if topic=='mamba':
   fig,axes=plt.subplots(2,1,figsize=(7,5),layout='constrained',sharex=True)
   axes[0].stem(range(8),records['input'],basefmt=' ');axes[0].set_ylabel('Input u' if en else '输入u',fontproperties=axisfont)
   a=np.array(records['retention']);axes[1].plot(range(8),a[:,0],marker='o',color='#2563eb',label='State 1' if en else '状态1');axes[1].plot(range(8),a[:,1],marker='s',color='#b45309',label='State 2' if en else '状态2');axes[1].set_ylim(0,1);axes[1].set_ylabel('Retention factor' if en else '保留系数',fontproperties=axisfont);axes[1].set_xlabel('Sequence position' if en else '序列位置',fontproperties=axisfont);axes[1].legend(prop=font,frameon=False);axes[1].set_xticks(range(8))
   caption='Computed input-dependent retention exp(ΔA) in the teaching scan. Coefficients are hand chosen; the curves are neither trained semantic importance nor an implementation of Mamba-2 or Mamba-3.' if en else '教学扫描计算的输入依赖保留系数exp(ΔA)。参数手工指定，曲线不是训练得到的语义重要性，也不是Mamba-2或Mamba-3实现。'
  elif topic=='graph-neural-networks':
   fig,axes=plt.subplots(1,2,figsize=(7,4.5),layout='constrained');height=450
   angle=np.arange(6)*2*np.pi/6;circle=np.stack([np.cos(angle),np.sin(angle)],axis=1);ang=np.arange(3)*2*np.pi/3;tri=np.stack([np.cos(ang),np.sin(ang)],axis=1)*.45;positions=[circle,np.concatenate([tri+[-.75,0],tri+[.75,0]])]
   for ax,pos,edges,label in zip(axes,positions,records['edges'],['Six-node cycle','Two triangles'] if en else ['六节点环','两个三角形']):
    for a,b in edges:
     if a<b:ax.plot(pos[[a,b],0],pos[[a,b],1],color='#94a3b8',zorder=1)
    ax.scatter(pos[:,0],pos[:,1],s=460,color='#dbeafe',edgecolors='#2563eb',zorder=2)
    for i,(x,y) in enumerate(pos):ax.text(x,y,str(i),ha='center',va='center',fontsize=14)
    ax.set_aspect('equal');ax.set_xlim(-1.5,1.5);ax.set_ylim(-1.3,1.3);ax.axis('off');ax.set_title(label,fontproperties=axisfont)
   g=records['embeddings'][0];fig.supxlabel(('Same four-layer sum: ' if en else '四层后图和相同：')+f'({g[0]:.6f}, {g[1]:.6f})',fontproperties=font)
   caption='Actual counterexample graphs, with identical initial node features and two neighbors per node. Each line stands for paired directed edges. Displayed IDs are labels, not model inputs; four-layer readouts coincide.' if en else '实际反例图：节点初始特征相同，每个节点都有两个邻居。一条线表示双向成对边。图中编号仅供阅读，不是模型输入；四层读出相同。'
  else:
   fig,axes=plt.subplots(1,2,figsize=(7,5),layout='constrained')
   for col,(ax,label) in enumerate(zip(axes,['Classic GAT','GATv2-style score'] if en else ['经典GAT','GATv2式评分'])):
    vals=np.array([records[str(q)][col] for q in (-1.,1.)]);ax.imshow(vals,cmap='Blues',vmin=-2,vmax=2,aspect='equal')
    for i in range(2):
     for j in range(2):ax.text(j,i,f'{vals[i,j]:g}'+(' ★' if j==np.argmax(vals[i]) else ''),ha='center',va='center',color='white' if vals[i,j]>1 else '#0f172a',fontproperties=font)
    ax.set_xticks([0,1],['−1','+1']);ax.set_yticks([0,1],['−1','+1']);ax.set_xlabel('Key k' if en else '键k',fontproperties=axisfont);ax.set_ylabel('Query q' if en else '查询q',fontproperties=axisfont);ax.set_title(label,fontproperties=axisfont)
   caption='Computed raw scores on the same −2 to 2 color scale; stars mark the larger score in each row. The classic head always prefers key +1; the constructed GATv2-style score switches with the query. Scores are not probabilities.' if en else '原始计算分数共用−2至2色阶，星号标出每行较大值。经典头总偏好键+1，构造的GATv2式评分随查询切换。分数不是概率。'
  fig.patch.set_facecolor('white');fig.savefig(outdir/(lang+'.svg'),metadata={'Date':None});fig.savefig('/tmp/aiwiki-007d-'+topic+'-'+lang+'.png',dpi=110);plt.close(fig)

print('Regenerated six sequence and graph SVG charts.')
