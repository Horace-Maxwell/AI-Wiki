"""Two original teaching diagrams computed from the formal article programs."""
from pathlib import Path
from html import escape
import json,re

ROOT=Path(__file__).resolve().parents[1]
LABELS={
 'video-understanding':{
  'en':['What sampling leaves out','Available frames (seconds)','Selected: 0, 0.20, 0.40','Event at 0.08: missed','Reversing the same frames','No positions: same pooled result','With positions: difference','Shared tube mask','Rows: time; columns: patches','Gray: hidden; blue: visible','Attention score entries','Joint','Divided','Counts exclude class tokens.'],
  'zh':['采样留下了什么','可用帧（秒）','选中：0、0.20、0.40','0.08秒的事件：漏掉','反转同一组帧','无位置：池化结果相同','有位置：结果差异','时间共享管状遮罩','行是时间，列是图块','灰色遮挡，蓝色可见','注意力分数元素','联合','分离','计数不含类别token。']},
 'action-recognition':{
  'en':['A lower loss can still be wrong','Rightward: true class 1','Leftward: true class 0','One complete 3D update','Prediction: 0, 0','True labels: 1, 0','Consensus changes the answer','Mean scores → softmax','Softmax → mean','Class 0 probability','Duplicate detection','TP','FP','TP','Interpolated AP','Synthetic clips; not a benchmark.'],
  'zh':['损失下降，识别仍可能错','右移：真类别1','左移：真类别0','一次完整3D更新','预测：0、0','真值：1、0','共识方式改变答案','平均分数 → softmax','softmax → 平均','类别0概率','重复检测','真阳性','假阳性','真阳性','插值AP','合成片段，不是基准成绩。']}}

for topic,translations in LABELS.items():
 body=(ROOT/'src/content/articles/en'/f'{topic}.mdx').read_text();api={'__name__':'diagram_example'}
 exec(re.search(r'```python\n(.*?)\n```',body,re.S)[1],api)
 data=api['demo']();out=ROOT/'public/examples/vision'/topic;out.mkdir(parents=True,exist_ok=True)
 (out/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 for locale,w in translations.items():
  for mobile in [False,True]:
   width,height=(320,1060) if mobile else (940,730)
   parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',f'<title id="title">{escape(w[0])}</title><desc id="desc">{escape(w[-1])}</desc>','<rect width="100%" height="100%" rx="16" fill="#f4f8ff"/>']
   def text(x,y,s,size=17,color='#243650',bold=False):
    parts.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(s))}</text>')
   def rect(x,y,ww,hh,color,rx=0):parts.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="{rx}" fill="{color}"/>')
   text(20,34,w[0],17 if mobile else 27,bold=True)
   if topic=='video-understanding':
    text(20,85,w[1],17 if mobile else 21,bold=True)
    span=266 if mobile else 810
    rect(25,124,span,2,'#adbdd3')
    sample=data['sampling'];selected=set(sample['selected_indices']);events=set(sample['event_frames'])
    for i,t in enumerate(sample['available_times']):
     x=25+span*t/sample['available_times'][-1]
     color='#b45a13' if i in events else '#2563eb' if i in selected else '#adbdd3'
     parts.append(f'<circle cx="{x}" cy="125" r="6" fill="{color}"/>');text(x-10,153,f'{t:g}',12 if mobile else 17)
    text(20,191,w[2],16);text(20,221,w[3],17,'#b45a13')
    x,y=(20,292) if mobile else (20,320)
    text(x,y,w[4],18 if mobile else 23,bold=True);text(x,y+38,w[5],16)
    text(x,y+74,w[6],16)
    text(x,y+110,f'{data["with_position_reversal_mean_difference"]:.8f}',23,'#2563eb')
    x,y=(20,486) if mobile else (490,320)
    text(x,y,w[7],18 if mobile else 23,bold=True);text(x,y+31,w[8],15)
    for t,row in enumerate(data['tube_mask']):
     for p,hidden in enumerate(row):rect(x+p*41,y+53+t*38,32,29,'#adbdd3' if hidden else '#2563eb',4)
    text(x,y+193,w[9],16)
    x,y=(20,773) if mobile else (20,550)
    text(x,y,w[10],18 if mobile else 23,bold=True)
    for j,key in enumerate(['joint','divided']):text(x,y+40+j*43,f'{w[11+j]}: {data["score_entries"][key]:,}',19,'#2563eb' if j else '#243650')
   else:
    for row,key in enumerate(['right_pixels','left_pixels']):
     x=20;y=82+row*106
     text(x,y,w[1+row],16 if mobile else 21,bold=True)
     cell=10 if mobile else 15
     for t,frame in enumerate(data[key]):
      for r,line in enumerate(frame):
       for c,value in enumerate(line):rect(x+t*(cell*5+12)+c*cell,y+19+r*cell,cell-1,cell-1,'#2563eb' if value else '#dce5f2')
    x,y=(20,326) if mobile else (510,85)
    text(x,y,w[3],18 if mobile else 23,bold=True)
    text(x,y+41,f'{data["training"]["loss_before"]:.6f} → {data["training"]["loss_after"]:.6f}',19,'#2563eb')
    text(x,y+83,w[4],19,'#b45a13');text(x,y+117,w[5],19)
    x,y=(20,545) if mobile else (20,373)
    text(x,y,w[6],18 if mobile else 23,bold=True);text(x,y+30,w[9],15)
    for j,key in enumerate(['mean_scores_then_softmax','softmax_then_mean']):
     yy=y+67+j*88;value=data['consensus'][key][0];text(x,yy,w[7+j],16)
     span=225 if mobile else 335;rect(x,yy+15,span*value,19,'#2563eb' if j==0 else '#7998c8',3)
     text(x+span*value+8,yy+31,f'{value:.4f}',16)
    x,y=(20,844) if mobile else (510,373)
    text(x,y,w[10],18 if mobile else 23,bold=True)
    for j,tp in enumerate(data['duplicate_temporal_detection']['tp']):
     rect(x+j*83,y+27,72,36,'#dbeafe' if tp else '#fcebd9',5);text(x+j*83+9,y+51,w[11+j],15,'#2563eb' if tp else '#b45a13')
    text(x,y+107,f'{w[14]}: {data["duplicate_temporal_detection"]["ap"]:.4f}',20,'#2563eb')
   text(20,height-28,w[-1],15)
   parts.append('</svg>');(out/f'{locale}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('Rendered eight bilingual responsive diagrams and two actual-data files.')
