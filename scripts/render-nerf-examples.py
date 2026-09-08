"""Render original bilingual NeRF teaching figures from the actual NumPy model.

No benchmark data or upstream assets. Reuses the unpublished reference program;
run from any working directory. Existing numerical data must agree before reuse.
"""
from pathlib import Path
import html
import importlib.util
import json
import math
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / 'editorial/pending-010/preflight-010u/nerf.py'
DEST = ROOT / 'public/examples/vision/nerf'


def load_data():
    spec = importlib.util.spec_from_file_location('nerf_figure', PROGRAM)
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    fields, training, initial, history = model.train()
    o, d, target = model.dataset([.8, 4.2])
    prediction = model.hierarchical(o, d, *fields)[1]
    mse = float(np.mean((prediction-target)**2))
    recorded = json.loads((PROGRAM.parent/'nerf-output.json').read_text())
    assert math.isclose(mse, recorded['heldout_fine_mse'], rel_tol=1e-12, abs_tol=1e-12)
    rgb, weights, cache = model.composite(np.full((1,2), np.log(2)),
                                        np.array([[[1.,0,0],[0,0,1]]]), np.ones((1,2)), np.ones(3))
    return {'description': 'Synthetic scene; first of two held-out views. Loss is stochastic coarse plus fine training MSE, not test MSE.',
            'size': 6, 'camera_angle_radians': .8, 'target': target[:36].tolist(),
            'prediction': prediction[:36].tolist(), 'training_loss': history,
            'heldout_mse': mse, 'baseline_mse': recorded['training_mean_rgb_baseline_mse'],
            'weights': [*weights[0].tolist(), float(cache[7][0])], 'composite_rgb': rgb[0].tolist()}


def equivalent(a,b):
    if isinstance(a,dict): return isinstance(b,dict) and a.keys()==b.keys() and all(equivalent(v,b[k]) for k,v in a.items())
    if isinstance(a,list): return isinstance(b,list) and len(a)==len(b) and all(equivalent(v,w) for v,w in zip(a,b))
    if isinstance(a,(int,float)): return isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b


def figure(data,locale,mobile):
    zh=locale=='zh';width,height=(380,760) if mobile else (920,470)
    title='新视角，来自同一个小型场' if zh else 'One field, a new view'
    desc='四个训练视角；两个留出视角。合成数据，非论文基准。' if zh else 'Four training views; two held-out views. Synthetic data, not a paper benchmark.'
    elements=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
              f'<title id="title">{title}</title><desc id="desc">{desc}</desc>',
              '<style>text{font-family:Arial,"Noto Sans CJK SC",sans-serif;fill:#172b4d}.muted{fill:#53657d}.small{font-size:13px}.label{font-size:15px}.heading{font-size:20px;font-weight:700}</style>',
              f'<rect width="{width}" height="{height}" rx="16" fill="#f5f8fd"/>']
    def text(x,y,s,cls='label'):
        elements.append(f'<text x="{x}" y="{y}" class="{cls}">{html.escape(s)}</text>')
    text(20,32,title,'heading')
    subtitle=('6×6 像素 · 原创 NumPy 完整训练' if zh else '6×6 pixels · complete NumPy training')
    text(20,56,subtitle,'small muted')
    cell=24 if mobile else 28
    x2=204 if mobile else 232
    for x,key,label in [(20,'target','留出目标' if zh else 'Held-out target'),(x2,'prediction','网络预测' if zh else 'Prediction')]:
        text(x,86,label)
        for i,color in enumerate(data[key]):
            rgb=','.join(str(int(round(255*np.clip(v,0,1)))) for v in color)
            elements.append(f'<rect x="{x+i%6*cell}" y="{100+i//6*cell}" width="{cell}" height="{cell}" fill="rgb({rgb})"/>')
        elements.append(f'<rect x="{x}" y="100" width="{6*cell}" height="{6*cell}" fill="none" stroke="#cbd5e1"/>')
    note_y=272 if mobile else 296
    text(20,note_y,('两留出视角 MSE ' if zh else 'Two-view test MSE ')+f'{data["heldout_mse"]:.5f}','small')
    text(20,note_y+21,('训练均值基线 MSE ' if zh else 'Training-mean baseline MSE ')+f'{data["baseline_mse"]:.5f}','small muted')
    px,py,pw,ph=(46,366,292,128) if mobile else (526,130,348,126)
    text(px-26,py-42,'随机小批量训练损失' if zh else 'Stochastic minibatch loss')
    text(px-26,py-20,'粗 + 细 MSE · 对数坐标' if zh else 'Coarse + fine MSE · log scale','small muted')
    values=np.log10(data['training_loss']);lo,hi=-4.,0.
    for value in [-3,-2,-1]:
        y=py+ph*(hi-value)/(hi-lo)
        elements.append(f'<path d="M {px} {y} H {px+pw}" stroke="#dce4ef"/>')
        text(px-32,y+4,f'1e{value}','small muted')
    points=' '.join(f'{px+pw*i/(len(values)-1):.2f},{py+ph*(hi-v)/(hi-lo):.2f}' for i,v in enumerate(values))
    elements.append(f'<polyline points="{points}" fill="none" stroke="#2563eb" stroke-width="2"/>')
    text(px,py+ph+20,'1','small muted');text(px+pw-60,py+ph+20,'180 步' if zh else '180 steps','small muted')
    y=584 if mobile else 362
    text(20,y-20,'两层颜色为何不能交换顺序？' if zh else 'Why does layer order matter?')
    bw=width-40;start=20
    for weight,color in zip(data['weights'],['#dc635c','#4f79d7','#ffffff']):
        elements.append(f'<rect x="{start}" y="{y}" width="{bw*weight}" height="28" fill="{color}" stroke="#cbd5e1"/>')
        start+=bw*weight
    text(20,y+51,'红前层 50% · 蓝后层 25%' if zh else 'Front red 50% · rear blue 25%','small')
    text(20,y+72,'白背景 25% → RGB (0.75, 0.25, 0.50)' if zh else 'White background 25% → RGB (0.75, 0.25, 0.50)','small')
    if mobile:
        text(20,719,'合成场景；低像素实验，不代表真实重建质量。' if zh else 'Synthetic, low-resolution teaching scene.','small muted')
        if not zh:text(20,739,'No real-scene quality claim.','small muted')
    elements.append('</svg>')
    return '\n'.join(elements)+'\n'


if __name__=='__main__':
    data=load_data();DEST.mkdir(parents=True,exist_ok=True);path=DEST/'data.json'
    if path.exists():
        old=json.loads(path.read_text());assert equivalent(data,old),'Existing figure data changed; review before replacing'
        data=old
    else:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    for locale in ('zh','en'):
        for mobile in (False,True):
            (DEST/f'{locale}{"-mobile" if mobile else ""}.svg').write_text(figure(data,locale,mobile))
    print('Rendered four NeRF figures from actual training, held-out predictions and compositing.')
