"""Render original bilingual tracking diagrams from the manuscript's program."""
from pathlib import Path
import re,sys,types,json,html
ROOT=Path(__file__).resolve().parents[1]
formal=ROOT/'src/content/articles/en/object-tracking.mdx'
source=formal if formal.exists() else ROOT/'editorial/pending-010/object-tracking/en.mdx'
api=types.ModuleType('tracking_diagram');sys.modules[api.__name__]=api
exec(re.search(r'```python\n(.*?)\n```',source.read_text(),re.S).group(1),api.__dict__)
data=api.demo()
data['identity_rows']=[[1,1,2,2],[2,2,1,1]]
data['cyclic_template']=[0.,1.,.2,0.,0.,0.,0.,0.]
data['cyclic_search']=api.np.roll(data['cyclic_template'],2).tolist()
data['cyclic_response']=api.kernel_shift_response(data['cyclic_template'],data['cyclic_search'],api.np.eye(8)[0]).tolist()
out=ROOT/'public/examples/vision/object-tracking';out.mkdir(parents=True,exist_ok=True)
(out/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
BLUE='#2463eb';INK='#253b5b';MUTED='#8da8d1';ORANGE='#b45309'

def render(locale,mobile):
    W,H=(320,1150) if mobile else (960,760)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">']
    pick=lambda zh,en:zh if locale=='zh' else en
    title=pick('框正确，不保证身份正确','Correct boxes do not guarantee correct identities')
    desc=pick('合成四帧身份交换、指标、低分框恢复与循环对齐的实际结果。','Computed identity swaps, metrics, low-score recovery and circular alignment in synthetic examples.')
    parts.extend([f'<title id="title">{title}</title><desc id="desc">{desc}</desc>',f'<rect width="{W}" height="{H}" rx="16" fill="#f3f7ff"/>'])
    def text(x,y,label,size=16,color=INK,weight=400):
        parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="system-ui, -apple-system, BlinkMacSystemFont, sans-serif" font-size="{size}" font-weight="{weight}">{html.escape(str(label))}</text>')
    def rect(x,y,w,h,color):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{color}"/>')
    def heading(x,y,label):text(x,y,label,17 if mobile else 20,weight=700)
    text(20,34,pick('轨迹里的四个检查','Four checks on a trajectory'),18 if mobile else 24,weight=700)
    x1,y1=20,80
    heading(x1,y1,pick('1. 两人中途交换编号','1. IDs swap halfway through'))
    text(x1,y1+27,pick('每个框都准确；列为四帧','Exact boxes; columns are frames'),13)
    for row,ids in enumerate(data['identity_rows']):
        text(x1,y1+66+row*47,('A','B')[row],15,weight=700)
        for frame,identity in enumerate(ids):
            xx=x1+35+frame*(52 if mobile else 75);yy=y1+43+row*47
            rect(xx,yy,43 if mobile else 60,32,'#dbeafe' if identity==1 else '#e8dcfb')
            text(xx+15,yy+22,str(identity),16,BLUE if identity==1 else '#7040a0',700)
    text(x1,y1+159,pick('A、B表示两位真实对象','A and B are the true objects'),13)
    text(x1,y1+185,pick('身份切换：','Identity switches: ')+str(data['perfect_boxes_swapped_ids']['IDSW']),16,ORANGE)
    x2,y2=(20,334) if mobile else (510,80)
    heading(x2,y2,pick('2. 分数回答不同问题','2. Three different measures'))
    scores=data['perfect_boxes_swapped_ids']
    for i,key in enumerate(['MOTA','IDF1','HOTA']):
        yy=y2+37+i*58;value=scores[key]
        text(x2,yy,key,14,weight=700)
        bw=195 if mobile else 315
        rect(x2,yy+10,bw,13,'#e2eafa');rect(x2,yy+10,bw*value,13,BLUE)
        text(x2+bw+10,yy+22,f'{value:.4f}',13)
    text(x2,y2+222,pick('DetA = 1；AssA = 1/3','DetA = 1; AssA = 1/3'),14)
    x3,y3=(20,635) if mobile else (20,380)
    heading(x3,y3,pick('3. 保留第三帧的低分框','3. Keep the low-score third frame'))
    text(x3,y3+29,pick('分数：','Scores: ')+', '.join(str(v) for v in data['scores']),14)
    for row,key in enumerate(['recovered_ids','discarded_ids']):
        text(x3,y3+66+row*53,pick('保留','Keep') if row==0 else pick('丢弃','Drop'),14)
        for frame,ids in enumerate(data[key]):
            xx=x3+55+frame*(49 if mobile else 72);yy=y3+43+row*53
            rect(xx,yy,41 if mobile else 57,32,'#dbeafe' if ids else '#ffedd5')
            text(xx+14,yy+22,str(ids[0]) if ids else '—',16,BLUE if ids else ORANGE,700)
    text(x3,y3+169,pick('丢弃后漏一帧，没有切换身份','Dropping misses a frame; no ID switch'),13,ORANGE)
    x4,y4=(20,904) if mobile else (510,380)
    heading(x4,y4,pick('4. 循环移位的方向','4. Direction of circular alignment'))
    cell=25 if mobile else 38
    for row,key in enumerate(['cyclic_template','cyclic_search']):
        text(x4,y4+35+row*48,pick('模板','Template') if row==0 else pick('右移2','Shift +2'),13)
        for i,value in enumerate(data[key]):
            xx=x4+66+i*cell;yy=y4+17+row*48
            rect(xx,yy,cell-3,25,BLUE if value>.5 else (MUTED if value else '#dce5f3'))
            text(xx+2,yy+17,f'{value:g}',11,'white' if value>.5 else INK)
    text(x4,y4+134,pick('长度8：对齐需再 roll ','Length 8: align with another roll ')+str(data['cyclic_alignment_roll']),14,BLUE)
    text(x4,y4+161,pick('核回归响应峰值：','Kernel response peak: ')+f"{data['cyclic_alignment_peak']:.4f}",13)
    text(20,H-24,pick('合成输入的实际计算，不是基准成绩。','Computed synthetic examples, not benchmark scores.'),12)
    parts.append('</svg>');return '\n'.join(parts)+'\n'

for locale in ['en','zh']:
    for mobile in [False,True]:
        (out/(locale+('-mobile' if mobile else '')+'.svg')).write_text(render(locale,mobile))
print('Rendered four SVGs and data.json from the complete manuscript program.')
