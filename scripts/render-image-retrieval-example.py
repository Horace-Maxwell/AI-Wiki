"""Original pixel/ranking diagrams, computed from the formal article program."""
from pathlib import Path
from html import escape
import json,re

ROOT=Path(__file__).resolve().parents[1]
body=(ROOT/'src/content/articles/en/image-retrieval.mdx').read_text()
api={'__name__':'retrieval_figure'}
exec(re.search(r'```python\n(.*?)\n```',body,re.S)[1],api)
data=api['demo']()
out=ROOT/'public/examples/vision/image-retrieval';out.mkdir(parents=True,exist_ok=True)
(out/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
labels={
 'en':['Same tiles, different pictures','Query','Shuffled','Translated','Global score: a tie','Geometry checks the positions','Matching translations','ID0: shuffled','ID1: translated','Ordinary AP','Oxford AP','Before → after reranking','Two AP conventions','One negative, then one positive','Candidate search can miss','Query 0.99; centers 0 and 2','One list: 0 (wrong)','Two lists: 1.01 (nearest)','Synthetic pixels; translation only.'],
 'zh':['图块相同，图片不同','查询','打乱位置','整体平移','全局得分：并列','几何检查保留的位置','支持同一平移的匹配','ID0：打乱图','ID1：平移图','普通AP','Oxford AP','重排之前 → 之后','两种AP约定','先一个负例，再一个正例','候选搜索可能漏掉答案','查询0.99；中心0和2','探一个列表：0（错误）','探两个列表：1.01（最近）','合成像素；仅验证平移。']}
for locale,w in labels.items():
 for mobile in [False,True]:
  width,height=(320,1130) if mobile else (940,780)
  parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',f'<title id="title">{escape(w[0])}</title><desc id="desc">{escape(w[-1])}</desc>','<rect width="100%" height="100%" rx="16" fill="#f4f8ff"/>']
  def text(x,y,t,size=18,color='#243650',weight=400):
   parts.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(t))}</text>')
  def rect(x,y,ww,hh,color,rx=0):parts.append(f'<rect x="{x}" y="{y}" width="{ww}" height="{hh}" rx="{rx}" fill="{color}"/>')
  text(20,34,w[0],18 if mobile else 27,weight=700)
  for j,key in enumerate(['query_pixels','shuffled_pixels','shifted_pixels']):
   x=20+j*(98 if mobile else 295);y=78 if mobile else 95
   text(x,y,w[j+1],15 if mobile else 21,weight=700)
   cells=data[key];cell=8 if mobile else 14
   for row,line in enumerate(cells):
    for col,val in enumerate(line):rect(x+col*cell,y+20+row*cell,cell-1,cell-1,'#2563eb' if val else '#dce5f2')
  text(20,190 if mobile else 245,w[4],18 if mobile else 23,weight=700)
  for j in range(2):
   x=20;y=(224 if mobile else 281)+j*44
   text(x,y,w[7+j],16)
   rect(x+140,y-15,70 if mobile else 210,16,'#7998c8',3)
   text(x+(219 if mobile else 360),y,f'{data["global_scores"][j]:.2f}',16)
  x=20;y=337 if mobile else 410
  text(x,y,w[5],18 if mobile else 23,weight=700)
  text(x,y+29,w[6],15 if mobile else 18)
  for j in range(2):
   yy=y+63+j*49;n=data['geometry'][j]['inliers'];text(x,yy,w[7+j],16)
   for i in range(n):rect(x+140+i*18,yy-15,13,18,'#2563eb' if j else '#b45a13',3)
   text(x+252,yy,n,16)
  text(x,y+161,w[11],16)
  text(x,y+195,f'{w[9]}: {data["before"]["ap"]:.2f} → {data["after"]["ap"]:.2f}',20,color='#2563eb')
  x,y=(20,625) if mobile else (490,285)
  text(x,y,w[12],18 if mobile else 23,weight=700)
  text(x,y+30,w[13],15 if mobile else 18)
  for j,(name,key) in enumerate([(w[9],'ap'),(w[10],'oxford_ap')]):
   yy=y+71+j*52;text(x,yy,name,17);text(x+158,yy,f'{data["ap_conventions"][key]:.2f}',25,color='#2563eb')
  x,y=(20,827) if mobile else (490,495)
  text(x,y,w[14],18 if mobile else 23,weight=700)
  text(x,y+32,w[15],15 if mobile else 18)
  text(x,y+79,w[16],17,color='#b45a13')
  text(x,y+122,w[17],17,color='#2563eb')
  text(20,height-36,w[-1],16)
  parts.append('</svg>');(out/f'{locale}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('Rendered four image-retrieval diagrams and actual measured data.')
