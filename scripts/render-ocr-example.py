"""Original OCR diagrams derived from the published example, without a model download."""
from pathlib import Path
from html import escape
import json,re
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
body=(ROOT/'src/content/articles/en/ocr.mdx').read_text()
api={'__name__':'ocr_figure_example'}
exec(re.search(r'```python\n(.*?)\n```',body,re.S)[1],api)
result=api['demo']();glyph=api['glyph_line']('AA')[:,:,0]
data={'result':result,'inputGlyph':glyph.tolist(),'collapsePath':[1,1,0,1],
      'collapsedPath':list(api['collapse']([1,1,0,1])),
      'frameProbabilities':[[.4,.35,.25],[.4,.35,.25]],
      'counterexampleIsSeparateFromTraining':True}
out=ROOT/'public/examples/vision/ocr';out.mkdir(parents=True,exist_ok=True)
(out/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
words={
 'en':['Alignment and transcription','Blank separates repeats','Path:','Collapse:','_ = blank, not a space',
       'Best path ≠ best label','Both frames: blank .40 / A .35 / B .25','Greedy: empty','Summed label: A',
       'A A + A _ + _ A','One synthetic training step','Target:','Actual greedy:','Loss falls; transcription is still wrong.'],
 'zh':['对齐与转录','blank隔开重复字符','路径：','折叠：','_ 是blank，不是真正的空格',
       '最佳路径 ≠ 最佳文字串','两帧均为：blank .40 / A .35 / B .25','贪心：空串','标签求和：A',
       'A A + A _ + _ A','一次合成样本训练','目标：','实际贪心：','损失下降，转录仍然错误。']}
for locale,w in words.items():
 for mobile in [False,True]:
  width,height=(320,1020) if mobile else (900,635)
  parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',
         f'<title id="title">{escape(w[0])}</title><desc id="desc">{escape(w[-1])}</desc>',
         '<rect width="100%" height="100%" rx="16" fill="#f4f8ff"/>']
  def text(x,y,value,size=18,color='#243650',weight=400):
   parts.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(value))}</text>')
  text(20,35,w[0],21 if mobile else 27,weight=700)
  x,y=(20,90) if mobile else (35,110)
  text(x,y,w[1],19 if mobile else 22,weight=700)
  text(x,y+35,w[2])
  for i,symbol in enumerate(['A','A','_','A']):
   bx=x+i*56;parts.append(f'<rect x="{bx}" y="{y+49}" width="46" height="42" rx="6" fill="{"#dce5f2" if symbol=="_" else "#dbeafe"}"/>')
   text(bx+14,y+77,symbol,24,color='#2563eb' if symbol!='_' else '#52627d')
  text(x,y+127,w[3]+' AA',23,color='#2563eb')
  text(x,y+159,w[4],17)
  x,y=(20,325) if mobile else (475,110)
  text(x,y,w[5],19 if mobile else 22,weight=700)
  if mobile:
   text(x,y+32,'blank .40 / A .35 / B .25',17)
   text(x,y+57,'× 2 frames' if locale=='en' else '两帧相同',17)
  else:text(x,y+36,w[6],17)
  for i,(label,value,color) in enumerate([(w[7],result['emptyLabelProbability'],'#64748b'),(w[8],result['bestLabelProbability'],'#2563eb')]):
   yy=y+95+i*95;text(x,yy,label,18)
   span=210 if mobile else 310
   parts.append(f'<rect x="{x}" y="{yy+12}" width="{value/.5*span}" height="22" rx="5" fill="{color}"/>')
   text(x+value/.5*span+7,yy+30,f'{value:.4f}',17,color)
  text(x,y+251,w[9],18,color='#2563eb')
  x,y=(20,658) if mobile else (35,400)
  text(x,y,w[10],19 if mobile else 22,weight=700)
  cell=11 if mobile else 13
  for row in range(7):
   for col in range(11):
    parts.append(f'<rect x="{x+col*cell}" y="{y+24+row*cell}" width="{cell-1}" height="{cell-1}" fill="{"#2563eb" if glyph[row,col] else "#dfe8f6"}"/>')
  ty=y+140 if mobile else y+40;tx=x if mobile else x+185
  target=''.join('_AB'[k] for k in result['target']);prediction=''.join('_AB'[k] for k in result['networkGreedyAfter'])
  text(tx,ty,w[11]+target,20)
  text(tx,ty+32,w[12]+prediction,20,color='#b45a13')
  text(tx,ty+66,f'{result["lossBefore"]:.4f} → {result["lossAfterOneStep"]:.4f}',21,color='#2563eb')
  if mobile and locale=='en':
   text(x,ty+111,'Loss falls;',18);text(x,ty+138,'transcription is still wrong.',18)
  else:text(x,y+(283 if mobile else 192),w[-1],18)
  parts.append('</svg>');(out/f'{locale}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('Rendered four OCR diagrams and measured data from formal article code.')
