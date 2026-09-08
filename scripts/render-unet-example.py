"""Render spatial topology from the formal U-Net example, using original SVG graphics."""
from pathlib import Path
import re,json
from html import escape
root=Path(__file__).resolve().parents[1];api={'__name__':'diagram_example'}
exec(re.search(r'```python\n(.*?)\n```',(root/'src/content/articles/en/unet.mdx').read_text(),re.S)[1],api)
np=api['np'];parameters=api['make_parameters']();logits,trace,_=api['forward'](np.zeros((64,64,1)),parameters)
skips=[s for name,s in trace if name=='skip'];ups=[s for name,s in trace if name=='upsampled'];decoded=[s for name,s in trace if name=='decoded'];bottleneck=next(s for name,s in trace if name=='bottleneck')
assert skips==[[60,60,2],[26,26,4]] and ups==[[18,18,4],[28,28,2]] and decoded==[[14,14,4],[24,24,2]]
crops=[(skip[0]-up[0])//2 for skip,up in zip(reversed(skips),ups)]
out=root/'public/examples/vision/unet';out.mkdir(parents=True,exist_ok=True)
data={'input':[64,64,1],'trace':trace,'cropPerSideDeepToShallow':crops,'targetCropPerSide':(64-logits.shape[0])//2,'parameters':sum(v.size for v in api['parameter_items'](parameters).values())}
(out/'data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
for lang in ['en','zh']:
    titles=['Input','Contract 1','Contract 2','Bottleneck','Expand 2','Expand 1','Class logits'] if lang=='en' else ['输入','收缩1','收缩2','瓶颈','扩张2','扩张1','类别logit']
    details=['64×64×1','60×60×2','26×26×4','9×9×8','14×14×4','24×24×2','24×24×2']
    note='Original two-level teaching model; each block has two valid 3×3 convolutions.' if lang=='en' else '原创两层级教学模型；每个收缩／扩张块含两次有效3×3卷积。'
    for mobile in [False,True]:
        width,height=(420,920) if mobile else (900,500)
        parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" lang="{lang}">',
               f'<title id="title">{escape("U-Net spatial trace" if lang=="en" else "U-Net空间尺寸路径")}</title><desc id="desc">{escape(note)}</desc>',
               '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0,0 L7,3.5 L0,7 Z" fill="#245aff"/></marker></defs>',
               f'<rect width="{width}" height="{height}" rx="14" fill="#f7f9ff"/>',
               '<g font-family="system-ui,sans-serif" fill="#172033">']
        def path(d,dashed=False):parts.append(f'<path d="{d}" fill="none" stroke="#245aff" stroke-width="2" '+('stroke-dasharray="6 4" ' if dashed else '')+'marker-end="url(#arrow)"/>')
        def text(x,y,value,size=15,anchor='middle',extra=''):parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" {extra}>{escape(value)}</text>')
        def box(index,x,y,w=220,h=76):
            parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="#ffffff" stroke="#ccd8ee"/>')
            text(x+w/2,y+23,titles[index],17,extra='font-weight="650"')
            if index in [4,5]:
                number=0 if index==4 else 1
                text(x+w/2,y+45,('Concat ' if lang=='en' else '拼接 ')+str(2*ups[number][2])+(' channels' if lang=='en' else '通道'),15)
                text(x+w/2,y+66,details[index],18)
            else:text(x+w/2,y+51,details[index],20)
        if mobile:
            ys=[25,145,265,385,505,625,745]
            for a,b in zip(ys,ys[1:]):path(f'M210,{a+76} V{b}')
            path('M90,183 H20 V663 H90',True);path('M90,303 H53 V543 H90',True)
            text(15,520,('Crop 16 / side' if lang=='en' else '每侧裁16'),13,extra='transform="rotate(-90 15 520)"')
            text(48,441,('Crop 4 / side' if lang=='en' else '每侧裁4'),13,extra='transform="rotate(-90 48 441)"')
            for i,y in enumerate(ys):box(i,90,y,240)
            text(210,850,'pool: ÷2 · up-conv: ×2' if lang=='en' else '池化：÷2 · 上卷积：×2',17)
            text(210,882,('Target crop: 20 pixels / side' if lang=='en' else '原目标图每侧裁20像素'),16)
        else:
            positions={0:(24,20),1:(24,140),2:(24,260),3:(340,385),4:(656,260),5:(656,140),6:(656,20)}
            path('M134,96 V140');path('M134,216 V260');path('M134,336 V423 H340')
            path('M560,423 H766 V336');path('M766,260 V216');path('M766,140 V96')
            path('M244,178 H656',True);path('M244,298 H656',True)
            for i,(x,y) in positions.items():box(i,x,y)
            text(450,162,('Crop 60→28: 16 / side' if lang=='en' else '裁剪60→28：每侧16'),16)
            text(450,282,('Crop 26→18: 4 / side' if lang=='en' else '裁剪26→18：每侧4'),16)
            text(182,242,'pool ÷2' if lang=='en' else '池化÷2',14);text(704,242,'up ×2' if lang=='en' else '上卷积×2',14)
            text(450,483,note,15)
        parts+=['</g></svg>'];(out/f'{lang}{"-mobile" if mobile else ""}.svg').write_text('\n'.join(parts)+'\n')
print('Rendered bilingual U-Net diagrams from the executed formal spatial trace.')
