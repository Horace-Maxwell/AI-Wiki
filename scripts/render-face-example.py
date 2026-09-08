"""Original angular-logit and threshold diagrams from formal article code."""
from pathlib import Path
from html import escape
import json,re
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
body=(ROOT/'src/content/articles/en/face-recognition.mdx').read_text()
api={'__name__':'face_figure_example'}
exec(re.search(r'```python\n(.*?)\n```',body,re.S)[1],api)
_,_,_,plain=api['angular_loss']([[1.,1.]],np.eye(2),[0],scale=4,margin=0)
_,_,_,angular=api['angular_loss']([[1.,1.]],np.eye(2),[0],scale=4,margin=.2)
result=api['demo']()
data={'result':result,'plainLogits':plain[0].tolist(),'angularLogits':angular[0].tolist(),
      'validationImpostors':[.1,.2,.4,.4,.6],'testImpostors':[.2,.5,.65,.7],
      'trainingMargin':.2,'evaluationScoresAreHandConstructed':True}
out=ROOT/'public/examples/vision/face-recognition';out.mkdir(parents=True,exist_ok=True)
(out/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
labels={
 'en':['Training and testing ask different questions','The same feature, different target logit',
       'No margin','Angular margin 0.2','Other logit stays unchanged',
       'Freeze the validation threshold','Validation nonmate scores','Test nonmate scores',
       'Accept score ≥ threshold','Validation: 0 / 5 false matches','Test: 2 / 4 false matches',
       'Synthetic CNN: 64 parameters','One update:','Separate score fixtures; no face accuracy claim'],
 'zh':['训练与测试，回答不同的问题','同一特征，不同的目标logit',
       '无间隔','角度间隔0.2','其他类别logit保持不变',
       '冻结验证集选出的阈值','验证集：不同身份分数','测试集：不同身份分数',
       '分数达到阈值才接受','验证集：0 / 5误匹配','测试集：2 / 4误匹配',
       '合成CNN：64个参数','更新一步：','独立分数例子，不是人脸识别准确率']}
for locale,words in labels.items():
 for mobile in [False,True]:
  width,height=(320,955) if mobile else (900,625)
  parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
         f'<title id="title">{escape(words[0])}</title><desc id="desc">{escape(words[-1])}</desc>',
         '<rect width="100%" height="100%" rx="16" fill="#f4f8ff"/>']
  def text(x,y,value,size=18,color='#243650',weight=400):
   parts.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(value))}</text>')
  def line(x,y,x2,y2,color='#9caec6',dash=False):
   parts.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2"'+(' stroke-dasharray="4 4"' if dash else '')+'/>')
  if mobile and locale=='en':
   text(18,30,'Training and testing',21,weight=700);text(18,57,'ask different questions',21,weight=700)
  else:text(18,34,words[0],18 if mobile else 26,weight=700)
  left,top=(20,110) if mobile else (35,108)
  if mobile and locale=='en':
   text(left,top,'Same feature, target logit',18,weight=700)
  else:text(left,top,words[1],18 if mobile else 20,weight=700)
  span=260 if mobile else 330
  for i,(label,val,color) in enumerate([(words[2],plain[0,0],'#64748b'),(words[3],angular[0,0],'#2563eb')]):
   y=top+38+i*83;text(left,y,label)
   parts.append(f'<rect x="{left}" y="{y+12}" width="{val/4*span}" height="22" rx="5" fill="{color}"/>')
   text(left+val/4*span+7,y+30,f'{val:.3f}',17,color)
  text(left,top+205,words[4],16 if mobile else 18)
  text(left,top+234,f'{plain[0,1]:.3f} → {angular[0,1]:.3f}',20,color='#2563eb')
  px,py=(20,417) if mobile else (475,108)
  text(px,py,words[5],18 if mobile else 20,weight=700)
  span=266 if mobile else 350
  for i,(values,label) in enumerate([(data['validationImpostors'],words[6]),(data['testImpostors'],words[7])]):
   y=py+55+i*125;text(px,y,label,18);axis=y+45
   line(px,axis,px+span,axis)
   threshold=result['validationThreshold'];tx=px+threshold*span
   line(tx,y+9,tx,axis+23,'#2563eb',True)
   text(px,axis+25,'0',14);text(px+span-8,axis+25,'1',14)
   seen={}
   for v in values:
    offset=seen.get(v,0);seen[v]=offset+1;cx=px+v*span;cy=axis-11*offset
    color='#c75b14' if v>=threshold else '#0f8b73'
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="{color}"/>')
  text(px,py+288,'t > 0.6',18,color='#2563eb')
  text(px+90,py+288,words[8],14 if mobile else 16)
  y=py+325
  text(px,y,words[9],18,color='#0f8b73');text(px,y+29,words[10],18,color='#c75b14')
  by=837 if mobile else 530
  text(20 if mobile else 35,by,words[11],18 if mobile else 20,weight=700)
  text(20 if mobile else 35,by+32,words[12]+f' {result["lossBefore"]:.4f} → {result["lossAfterOneStep"]:.4f}',18,color='#2563eb')
  if mobile and locale=='en':
   text(20,by+66,'Separate score fixtures;',16);text(20,by+89,'no face accuracy claim',16)
  else:text(20 if mobile else 35,by+66,words[-1],16 if mobile else 18)
  parts.append('</svg>');(out/f'{locale}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('Four face diagrams and measured data rendered from formal code.')
