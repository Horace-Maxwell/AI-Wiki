"""Render original bilingual Gaussian splatting teaching figures from the actual NumPy model.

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
PROGRAM = ROOT / 'editorial/pending-010/preflight-010v/gaussians.py'
DEST = ROOT / 'public/examples/vision/gaussian-splatting'


def load_data():
    spec = importlib.util.spec_from_file_location('gaussian_figure', PROGRAM)
    model = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(model)
    fields, cameras, targets, history = model.train()
    tests=[model.camera(a) for a in [.8,4.1]]
    target=np.array([model.render(model.initialize(True),cam)[0] for cam in tests])
    prediction=np.array([model.render(fields,cam)[0] for cam in tests])
    mse=float(np.mean((prediction-target)**2))
    recorded=json.loads((PROGRAM.parent/'gaussians-output.json').read_text())
    assert math.isclose(mse,recorded['heldout_mse'],rel_tol=1e-12,abs_tol=1e-12)
    ellipses=[]
    for i in range(3):
        cov,_=model.covariance(fields['log_scale'][i],fields['quaternion'][i])
        uv,screen,z,_=model.project(fields['mean'][i],cov,tests[0])
        eig,axes=np.linalg.eigh(screen)
        theta=np.linspace(0,2*np.pi,81)
        points=uv+(axes@np.diag(np.sqrt(eig))@np.stack([np.cos(theta),np.sin(theta)])).T
        ellipses.append({'center':uv.tolist(),'screen_covariance':screen.tolist(),'points':points.tolist()})
    original=model.initialize(True);children=model.split(original,0)
    parent_volume=float(np.exp(original['log_scale'][0]).prod())
    ratio=float(np.exp(children['log_scale'][-2:]).prod(axis=1).sum()/parent_volume)
    return {'description':'Synthetic scene; first of two held-out views. Ellipses have Mahalanobis radius one, not object boundaries or uncertainty claims.',
            'size':8,'camera_angle_radians':.8,'target':target[0].tolist(),'prediction':prediction[0].tolist(),
            'training_loss':history,'heldout_mse':mse,'baseline_mse':recorded['training_mean_baseline_mse'],
            'projected_ellipses':ellipses,'kernel_integral_ratios':[1.,2.,ratio]}


def equivalent(a,b):
    if isinstance(a,dict): return isinstance(b,dict) and a.keys()==b.keys() and all(equivalent(v,b[k]) for k,v in a.items())
    if isinstance(a,list): return isinstance(b,list) and len(a)==len(b) and all(equivalent(v,w) for v,w in zip(a,b))
    if isinstance(a,(int,float)): return isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b


def figure(data,locale,mobile):
    zh=locale=='zh';width,height=(380,820) if mobile else (920,540)
    title='三个高斯，学出一个新视角' if zh else 'Three learned Gaussians'
    desc='四个训练视角；两个留出视角。合成数据，非论文基准。' if zh else 'Four training views; two held-out views. Synthetic data, not a paper benchmark.'
    elements=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
              f'<title id="title">{title}</title><desc id="desc">{desc}</desc>',
              '<style>text{font-family:Arial,"Noto Sans CJK SC",sans-serif;fill:#172b4d}.muted{fill:#53657d}.small{font-size:13px}.label{font-size:15px}.heading{font-size:20px;font-weight:700}</style>',
              f'<rect width="{width}" height="{height}" rx="16" fill="#f5f8fd"/>']
    def text(x,y,s,cls='label'):
        elements.append(f'<text x="{x}" y="{y}" class="{cls}">{html.escape(s)}</text>')
    text(20,32,title,'heading')
    subtitle=('8×8 像素 · 全部 69 参数训练' if zh else '8×8 pixels · 69 trained parameters')
    text(20,56,subtitle,'small muted')
    cell=18 if mobile else 21
    x2=204 if mobile else 232
    for x,key,label in [(20,'target','留出目标' if zh else 'Held-out target'),(x2,'prediction','预测与投影形状' if zh else 'Prediction + shapes')]:
        text(x,86,label)
        for i,color in enumerate(data[key]):
            rgb=','.join(str(int(round(255*np.clip(v,0,1)))) for v in color)
            elements.append(f'<rect x="{x+i%8*cell}" y="{100+i//8*cell}" width="{cell}" height="{cell}" fill="rgb({rgb})"/>')
        elements.append(f'<rect x="{x}" y="100" width="{8*cell}" height="{8*cell}" fill="none" stroke="#cbd5e1"/>')
    # Draw real one-standard-deviation projected ellipses over predicted pixels.
    elements.append(f'<defs><clipPath id="shapes"><rect x="{x2}" y="100" width="{8*cell}" height="{8*cell}"/></clipPath></defs>')
    for ellipse in data['projected_ellipses']:
        points=' '.join(f'{x2+(x+.5)*cell:.2f},{100+(y+.5)*cell:.2f}' for x,y in ellipse['points'])
        elements.append(f'<polyline points="{points}" fill="none" stroke="white" stroke-width="3" clip-path="url(#shapes)"/>')
        elements.append(f'<polyline points="{points}" fill="none" stroke="#172b4d" stroke-width="1" clip-path="url(#shapes)"/>')
    note_y=272 if mobile else 296
    text(20,note_y,('两留出视角 MSE ' if zh else 'Two-view test MSE ')+f'{data["heldout_mse"]:.5f}','small')
    text(20,note_y+21,('训练均值基线 MSE ' if zh else 'Training-mean baseline MSE ')+f'{data["baseline_mse"]:.5f}','small muted')
    px,py,pw,ph=(46,366,292,128) if mobile else (526,130,348,126)
    text(px-26,py-42,'全训练视图的更新前误差' if zh else 'Pre-update training loss')
    text(px-26,py-20,'RGB MSE · 对数坐标' if zh else 'RGB MSE · log scale','small muted')
    values=np.log10(data['training_loss']);lo,hi=-5.,-2.
    for value in [-4,-3,-2]:
        y=py+ph*(hi-value)/(hi-lo)
        elements.append(f'<path d="M {px} {y} H {px+pw}" stroke="#dce4ef"/>')
        text(px-32,y+4,f'1e{value}','small muted')
    points=' '.join(f'{px+pw*i/(len(values)-1):.2f},{py+ph*(hi-v)/(hi-lo):.2f}' for i,v in enumerate(values))
    elements.append(f'<polyline points="{points}" fill="none" stroke="#2563eb" stroke-width="2"/>')
    text(px,py+ph+20,'1','small muted');text(px+pw-60,py+ph+20,'160 步' if zh else '160 steps','small muted')
    y=574 if mobile else 364
    text(20,y-20,'克隆与分裂：核积分比例' if zh else ('Kernel integrals' if mobile else 'Clone and split: kernel integrals'))
    for j,(value,label) in enumerate(zip(data['kernel_integral_ratios'],['原图元','克隆','分裂'] if zh else ['Parent','Clone','Split'])):
        yy=y+38*j
        text(20,yy+18,f'{label} {value:.4f}','small')
        elements.append(f'<rect x="150" y="{yy}" width="{(width-175)*value/2}" height="24" rx="3" fill="{["#64748b","#2563eb","#0891b2"][j]}"/>')
    text(20,y+132,'椭圆为一倍标准差投影，不是物体边界。' if zh else 'Ellipses: one standard deviation.','small muted')
    text(20,y+152,'积分比例不代表图像或物理质量守恒。' if zh else 'Kernel integrals are not image opacity.','small muted')
    if mobile:
        text(20,778,'合成场景；固定图元数训练，无实时性能声明。' if zh else 'Synthetic, fixed-count training.','small muted')
        if not zh:text(20,798,'No real-time performance claim.','small muted')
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
    print('Rendered four Gaussian splatting figures from actual training, projected ellipses and density-control calculations.')
