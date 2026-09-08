"""Render original pose counterexamples from the published article program."""
from pathlib import Path
import json
import re
from html import escape
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
article = (ROOT/'src/content/articles/en/pose-estimation.mdx').read_text()
api = {'__name__': 'pose_figure_example'}
exec(re.search(r'```python\n(.*?)\n```', article, re.S)[1], api)
result = api['demo']()
logits = np.full((1, 5, 7), -1000.)
logits[0, 2, [1, 5]] = 0
mean, probability = api['integral_xy'](logits)
data = {'result': result, 'probabilities': probability[0].tolist(),
        'expectedXY': mean[0].tolist(), 'peakXY': [[1, 2], [5, 2]],
        'startsXY': [[2, 2], [2, 6]], 'endsXY': [[8, 6], [8, 2]],
        'associationFieldIsOracle': True, 'cnnParameters': 127}
out = ROOT/'public/examples/vision/pose-estimation'
out.mkdir(parents=True, exist_ok=True)
(out/'data.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')

labels = {
    'en': ['Coordinates and connections', 'Two peaks, one expectation',
           'Peaks: (1,2), (5,2)', 'Mean: (3,2) — neither peak',
           'Who connects to whom?', 'Solid: correct oracle pairs',
           'Dotted: shorter wrong pairs', 'PAF scores, rows × columns',
           'Joint locations alone do not fix identity.',
           '127 parameters • one CNN step', 'Synthetic loss', 'Oracle PAF: no learned association'],
    'zh': ['坐标与连接：两个不同的问题', '两个峰，一个期望坐标',
           '峰：(1,2)、(5,2)', '均值：(3,2)，不在任何峰上',
           '谁应该连到谁？', '实线：真值方向场支持的配对',
           '虚线：更短的错误配对', 'PAF分数：行候选 × 列候选',
           '找对关节位置，不等于认对归属。',
           '127个参数 · CNN更新一步', '合成样本损失', '真值PAF：不是学出的关联']}

for locale, words in labels.items():
    for mobile in [False, True]:
        width, height = (320, 1070) if mobile else (900, 655)
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
                 f'<title id="title">{escape(words[0])}</title>',
                 '<desc id="desc">Original computed two-peak coordinate expectation and separate two-person oracle PAF association.</desc>',
                 '<rect width="100%" height="100%" rx="16" fill="#f4f8ff"/>']
        def text(x, y, value, size=18, color='#243650', weight=400):
            parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>')
        def line(x1,y1,x2,y2,color,dashed=False):
            dash=' stroke-dasharray="5 5"' if dashed else ''
            parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3"{dash}/>')
        text(18, 34, words[0], 18 if mobile else 26, weight=700)
        hx, hy = (20, 110) if mobile else (35, 125)
        cell = 38 if mobile else 43
        text(hx, hy-25, words[1], 18 if mobile else 21, weight=700)
        for y in range(5):
            for x in range(7):
                value=probability[0,y,x]
                parts.append(f'<rect x="{hx+x*cell}" y="{hy+y*cell}" width="{cell-2}" height="{cell-2}" rx="4" fill="{"#2563eb" if value else "#dce7f8"}"/>')
        cx,cy=hx+3.5*cell-1,hy+2.5*cell-1
        line(cx-9,cy-9,cx+9,cy+9,'#d97706');line(cx-9,cy+9,cx+9,cy-9,'#d97706')
        text(hx, hy+5*cell+29, words[2],18,color='#2563eb')
        text(hx, hy+5*cell+57, words[3],18,color='#a75b00')
        px, py = (25, 457) if mobile else (510, 140)
        text(px-5, py-28, words[4],18 if mobile else 21,weight=700)
        scale=36 if mobile else 44
        coords=lambda q:(px+(q[0]-2)*scale,py+(q[1]-2)*scale)
        for i in range(2):
            ax,ay=coords(data['startsXY'][i]);bx,by=coords(data['endsXY'][1-i])
            line(ax,ay,bx,by,'#94a3b8',True)
        for i,color in enumerate(['#2563eb','#0f8b73']):
            ax,ay=coords(data['startsXY'][i]);bx,by=coords(data['endsXY'][i])
            line(ax,ay,bx,by,color)
            for x,y in [(ax,ay),(bx,by)]:parts.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{color}"/>')
            text(ax-8,ay-15,'A'+str(i),16);text(bx-8,by-15,'B'+str(i),16)
        base = py+4*scale
        text(px-5,base+37,words[5],18,color='#2563eb')
        text(px-5,base+65,words[6],18,color='#65758d')
        sy=735 if mobile else 475
        text(20 if mobile else 35,sy,words[7],18,weight=700)
        for i,row in enumerate(result['pafScores']):
            text(30 if mobile else 45,sy+30*(i+1),'   '.join(f'{v:.3f}' for v in row),21)
        if mobile:
            text(20,840,words[8],17)
            text(20,898,words[9],18,weight=700)
            text(20,929,words[10],18)
            text(20,960,f'{result["lossBefore"]:.5f} → {result["lossAfterOneStep"]:.5f}',21,color='#2563eb')
            text(20,1020,words[11],17)
        else:
            text(510,440,words[8],18)
            text(400,505,words[9],20,weight=700)
            text(400,540,f'{words[10]}: {result["lossBefore"]:.5f} → {result["lossAfterOneStep"]:.5f}',20,color='#2563eb')
            text(35,615,words[11],18)
        parts.append('</svg>')
        (out/f'{locale}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('Rendered four pose diagrams and computed data from formal article code.')
