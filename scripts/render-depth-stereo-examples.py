"""Original computed SVG figures. Check current programs against recorded outputs.

The checked JSON bytes drive presentation so harmless cross-platform floating
roundoff cannot silently rewrite historical numerical records. Builds do not run
this manual renderer. No third-party figures or pretrained models are used.
"""
from pathlib import Path
import html
import json
import math
import re
import sys
import types

ROOT=Path(__file__).resolve().parents[1]
PREP=ROOT/'editorial/pending-010/preflight-010s'
BLUE='#2463eb';INK='#253b5b';ORANGE='#b45309';PALE='#e2eafa'

def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for key in a:compare(a[key],b[key])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y)
    elif isinstance(a,float):assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b)
    else:assert a==b,(a,b)

def results(topic,stem):
    source=ROOT/f'src/content/articles/en/{topic}.mdx'
    if not source.exists():source=ROOT/f'editorial/pending-010/{topic}/en.mdx'
    program=re.search(r'```python\n(.*?)\n```',source.read_text(),re.S).group(1)
    api=types.ModuleType('figure_'+stem);sys.modules[api.__name__]=api
    exec(compile(program,str(source),'exec'),api.__dict__)
    raw=(PREP/f'{stem}-output.json').read_bytes();checked=json.loads(raw)
    compare(api.demo(),checked)
    return checked,raw


def render(topic,data,locale,mobile):
    pick=lambda zh,en:zh if locale=='zh' else en
    width,height=(320,1080) if mobile else (960,680)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">']
    title=pick('深度估计的四次核对','Four checks on depth') if topic=='depth-estimation' else pick('立体视觉的四次核对','Four checks on stereo')
    description=pick('数值来自本文完整程序的合成输入，展示定义、训练和失败条件。','Values from the complete article program on synthetic inputs show definitions, training and failure cases.')
    parts.extend([f'<title id="title">{title}</title><desc id="desc">{description}</desc>',f'<rect width="{width}" height="{height}" rx="16" fill="#f3f7ff"/>'])
    def text(x,y,label,size=13,color=INK,weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-family="system-ui, -apple-system, BlinkMacSystemFont, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(str(label))}</text>')
    def rect(x,y,w,h,color):parts.append(f'<rect x="{x}" y="{y}" width="{w:.6f}" height="{h}" rx="3" fill="{color}"/>')
    def heading(x,y,label):text(x,y,label,17 if mobile else 20,weight=700)
    def bar(x,y,label,value,maximum,color=BLUE,formatted=None):
        length=188 if mobile else 320
        text(x,y,label,13,weight=700)
        rect(x,y+10,length,14,PALE);rect(x,y+10,length*value/maximum,14,color)
        text(x+length+10,y+22,f'{value:.6f}' if formatted is None else formatted,12)
    text(20,38,title,18 if mobile else 25,weight=700)
    positions=[(20,85),(20,325),(20,565),(20,805)] if mobile else [(24,100),(510,100),(24,370),(510,370)]
    if topic=='depth-estimation':
        x,y=positions[0];heading(x,y,pick('1. 深度不等于距离','1. Depth is not range'))
        value=data['ray_depth_two_range'][0]
        bar(x,y+43,pick('光轴深度 Z','Optical depth Z'),2,2.5,formatted='2.000000')
        bar(x,y+103,pick('到相机的距离','Camera-center range'),value,2.5)
        text(x,y+172,pick('同一点、同一长度单位','Same point, same length unit'),12)
        x,y=positions[1];heading(x,y,pick('2. 更新29个参数','2. Update 29 parameters'))
        before,after=data['supervised_loss_before'],data['supervised_loss_after']
        bar(x,y+43,pick('更新前损失','Loss before'),before,before)
        bar(x,y+103,pick('更新后损失','Loss after'),after,before)
        text(x,y+172,pick('一次更新；不是数据集成绩','One update; no benchmark claim'),12)
        x,y=positions[2];heading(x,y,pick('3. 缩放使用了真值','3. Scaling uses truth'))
        bar(x,y+43,pick('原始 AbsRel','Raw AbsRel'),data['raw_twice_depth']['AbsRel'],1,ORANGE)
        bar(x,y+103,pick('对齐后 AbsRel','Aligned AbsRel'),data['aligned_twice_depth']['AbsRel'],1)
        text(x,y+172,pick('真值给出缩放系数 ','Truth supplies scale ')+str(data['median_scale']),12)
        x,y=positions[3];heading(x,y,pick('4. 哪次变换有帮助？','4. Which warp helps?'))
        offsets=[0,60,117,237] if mobile else [0,95,185,330]
        labels=pick(['像素','重投影','原位置','保留'],['Pixel','Warp','Unwarped','Keep'])
        for off,label in zip(offsets,labels):text(x+off,y+37,label,11,weight=700)
        for i,(error,identity,keep) in enumerate(zip(data['minimum_reprojection'],[.3,.1],data['auto_mask'])):
            row=['AB'[i],f'{error:.1f}',f'{identity:.1f}',pick('是','yes') if keep else pick('否','no')]
            for off,label in zip(offsets,row):text(x+off,y+75+i*43,label,13,BLUE if keep else ORANGE)
        text(x,y+172,pick('严格小于；相等时不保留','Strict comparison rejects ties'),12)
    else:
        x,y=positions[0];heading(x,y,pick('1. 视差到深度','1. Disparity to depth'))
        for i,(depth,sigma,d) in enumerate(zip(data['depths_for_disparities_20_5'],data['sigma_depth_for_one_pixel'],[20,5])):
            bar(x,y+43+i*60,pick('视差 ','Disparity ')+str(d)+' px',depth,16,formatted=f'{depth:.1f} m')
        text(x,y+172,pick('一像素标准差 → ','1 px SD → ')+str(data['sigma_depth_for_one_pixel'][0])+' m, '+str(data['sigma_depth_for_one_pixel'][1])+' m',12)
        text(x,y+199,'f = 800 px; B = 0.1 m',12)
        x,y=positions[1];heading(x,y,pick('2. 一致也可能有错','2. Consistent can be wrong'))
        bar(x,y+43,pick('真实可见像素','Truly visible pixels'),data['visible_pixels'],108,formatted=str(data['visible_pixels']))
        bar(x,y+103,pick('一致性保留像素','Consistency retains'),data['consistency_retained'],108,formatted=str(data['consistency_retained']))
        text(x,y+172,pick(f"保留中：{data['consistent_visible_pixels']}可见 + {data['consistent_but_occluded']}被遮挡",f"Retained: {data['consistent_visible_pixels']} visible + {data['consistent_but_occluded']} hidden"),12,ORANGE)
        text(x,y+199,pick('合成图共108像素','108 synthetic pixels'),12)
        x,y=positions[2];heading(x,y,pick('3. 均值不是一个峰','3. A mean is not a mode'))
        for i,value in enumerate(data['soft_bimodal_probabilities']):
            bar(x,y+38+i*43,pick('视差'+str(i)+'的权重','Weight at d = '+str(i)),value,.5,formatted=f'{value:.2e}' if i==1 else f'{value:.2f}')
        text(x,y+192,pick('均值1，那里代价为10','Mean 1 has matching cost 10'),12,ORANGE)
        x,y=positions[3];heading(x,y,pick('4. 学习六个特征权重','4. Train six feature weights'))
        before,after=data['learned_loss_before'],data['learned_loss_after']
        bar(x,y+43,pick('更新前 MSE','MSE before'),before,before)
        bar(x,y+103,pick('更新后 MSE','MSE after'),after,before)
        text(x,y+172,pick('完整小模型，不是完整GC-Net','A tiny model, not full GC-Net'),12)
    text(20,height-20,pick('合成输入的实际计算，不是基准成绩。','Synthetic calculations; not benchmarks.'),12)
    parts.append('</svg>');return '\n'.join(parts)+'\n'


def main():
    for topic,stem in [('depth-estimation','depth'),('stereo-vision','stereo')]:
        data,raw=results(topic,stem);out=ROOT/f'public/examples/vision/{topic}';out.mkdir(parents=True,exist_ok=True)
        (out/'data.json').write_bytes(raw)
        for locale in ['en','zh']:
            for mobile in [False,True]:
                (out/(locale+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,data,locale,mobile))
    print('Rendered eight original SVGs; both programs agree with recorded numerical outputs.')

if __name__=='__main__':main()
