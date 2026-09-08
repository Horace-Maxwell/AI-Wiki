"""Original 010w numerical figures from the exact programs embedded in MDX.

Use --production after publication. Existing data is retained byte-for-byte when
recomputed values agree within 1e-12; disagreement fails rather than overwrites.
"""
from pathlib import Path
import argparse, hashlib, html, json, math, re, types
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--production',action='store_true');args=parser.parse_args()

def module(topic):
    path=ROOT/(f'src/content/articles/en/{topic}.mdx' if args.production else f'editorial/pending-010/{topic}/en.mdx')
    code=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
    if len(code)!=1:raise ValueError('Expected one full MDX program')
    m=types.ModuleType(topic);exec(compile(code[0],str(path),'exec'),m.__dict__)
    return m,hashlib.sha256((code[0]+'\n').encode()).hexdigest()

def sr_data():
    m,sha=module('super-resolution');p,hr,loss=m.train();test=m.dataset(8,29);low=m.downsample(test);up=m.resize(low)[0]
    pred=m.forward(up,p)[0];target=m.center_crop(test)
    predictions={name:m.center_crop(m.resize(low,kind=name)[0]) for name in ['nearest','linear','cubic']};predictions['learned']=pred
    checker=(-1.)**np.indices((12,12)).sum(axis=0);pair=np.stack([.5+.1*checker,.5-.1*checker])[:,:,:,None]
    return {'programSHA256':sha,'topic':'super-resolution','scope':'Original synthetic test; first held-out image, 8-image metrics, raw outputs. Display grayscale alone is clipped to [0,1].',
            'images':[low[0,:,:,0].tolist(),predictions['cubic'][0,:,:,0].tolist(),pred[0,:,:,0].tolist(),target[0,:,:,0].tolist()],
            'metrics':{k:m.metrics(v,target) for k,v in predictions.items()},'training_loss':loss,
            'ambiguity':[pair[0,:,:,0].tolist(),pair[1,:,:,0].tolist(),m.downsample(pair)[0,:,:,0].tolist()]}

def restoration_data():
    m,sha=module('image-restoration');p,stats,_,loss=m.train();test=m.dataset(8,61);rng=np.random.default_rng(62)
    noisy=test+rng.normal(0,.08,test.shape);denoised=m.denoise(noisy,p,stats);kernel=np.array([[0.,.05,.05],[.1,.35,.1],[.05,.1,.2]])
    degraded=m.blur(test,kernel)+rng.normal(0,.02,test.shape);quadratic=m.quadratic_restore(degraded,kernel);plugin,trace=m.learned_restore(degraded,kernel,p,stats)
    jac=m.denoiser_jacobian(noisy[:1,:4,:4],p,stats)
    return {'programSHA256':sha,'topic':'image-restoration','scope':'Original synthetic test; first held-out image, 8-image metrics. Raw metrics; display grayscale clipped. Separate zero-padded 4x4 Jacobian probe.',
            'images':[a[0,:,:,0].tolist() for a in [test,noisy,denoised,degraded,quadratic,plugin]],
            'metrics':{k:m.metrics(v,test) for k,v in [('noisy',noisy),('denoised',denoised),('blurred_noisy',degraded),('quadratic_prior',quadratic),('learned_plugin',plugin)]},
            'training_loss':loss,'plugin_data_residual':trace,'jacobian':jac.tolist(),'jacobian_asymmetry':float(np.max(np.abs(jac-jac.T))),'jacobian_norm':float(np.linalg.norm(jac,2))}

def equivalent(a,b):
    if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(equivalent(v,b[k]) for k,v in a.items())
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(equivalent(v,w) for v,w in zip(a,b))
    if isinstance(a,(int,float)):return isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b

class Canvas:
    def __init__(self,width,height,title,desc):
        self.width=width;self.height=height
        self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc"><title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(desc)}</desc>',
                '<style>text{font-family:Arial,"Noto Sans CJK SC",sans-serif;fill:#172b4d;font-size:14px}.small{font-size:12px;fill:#53657d}.heading{font-size:20px;font-weight:700}.section{font-size:16px;font-weight:700}</style>',f'<rect width="{width}" height="{height}" fill="#f5f8fd" rx="16"/>']
    def text(self,x,y,value,cls=''):
        self.s.append(f'<text x="{x}" y="{y}" class="{cls}">{html.escape(str(value))}</text>')
    def image(self,a,x,y,size=144):
        a=np.asarray(a);h,w=a.shape;cell=size/max(h,w)
        for row in range(h):
            for col in range(w):
                v=round(255*np.clip(a[row,col],0,1));self.s.append(f'<rect x="{x+col*cell:.3f}" y="{y+row*cell:.3f}" width="{cell:.3f}" height="{cell:.3f}" fill="rgb({v},{v},{v})"/>')
        self.s.append(f'<rect x="{x}" y="{y}" width="{w*cell}" height="{h*cell}" fill="none" stroke="#94a3b8"/>')
    def bars(self,rows,x,y,width,title):
        self.text(x,y,title,'section');largest=max(v for _,v in rows)
        for i,(label,value) in enumerate(rows):
            yy=y+30+48*i;self.text(x,yy,label);self.text(x+width-103,yy,f'{value:.3e}','small')
            self.s.append(f'<rect x="{x}" y="{yy+8}" width="{width*value/largest:.3f}" height="10" fill="#2563eb" rx="2"/>')
    def line(self,values,x,y,width,height,title,log=False):
        values=np.array(values);v=np.log10(values) if log else values;lo=float(v.min());hi=float(v.max());span=hi-lo or 1
        self.text(x-30,y-44,title,'section')
        self.text(x-30,y-22,'log10 MSE' if log else 'MSE','small')
        for t in [0,.5,1]:
            level=lo+span*t;yy=y+height*(1-t);self.s.append(f'<path d="M{x} {yy} H{x+width}" stroke="#dce4ef"/>')
            self.text(x,yy-5,f'{level:.2f}' if log else f'{level:.2e}','small')
        points=' '.join(f'{x+width*i/(len(v)-1):.2f},{y+height*(hi-z)/span:.2f}' for i,z in enumerate(v))
        self.s.append(f'<polyline points="{points}" fill="none" stroke="#0891b2" stroke-width="2"/>')
        self.text(x,y+height+20,'1','small');self.text(x+width-35,y+height+20,str(len(v)),'small')
    def end(self):return '\n'.join(self.s+['</svg>'])+'\n'

def sr_figure(d,locale,mobile):
    zh=locale=='zh';w,h=(380,1440) if mobile else (920,850)
    title='增加像素，不等于找回细节' if zh else 'More pixels, missing detail'
    c=Canvas(w,h,title,('原创合成留出实验。图像使用首张样本，指标汇总八张；仅显示灰度裁至零到一，计算保留原值。' if zh else d['scope']));c.text(20,33,title,'heading')
    c.text(20,58,'首张留出图；表中误差汇总八张图' if zh else 'First held-out image; metrics use all eight.','small')
    labels=['观测 6×6','三次插值 8×8','网络输出 8×8','目标中央 8×8'] if zh else ['Observed 6×6','Cubic 8×8','Learned 8×8','Target crop 8×8']
    for i,(a,label) in enumerate(zip(d['images'],labels)):
        x=20+(185 if mobile else 225)*(i%2 if mobile else i);y=95+190*(i//2 if mobile else 0)
        c.text(x,y,label);c.image(a,x,y+14)
    c.text(20,470 if mobile else 280,'灰度显示裁至[0,1]，指标使用原值。' if zh else ('Display clips; metrics use raw values.' if mobile else 'Display clips grayscale to [0,1]; metrics use raw values.'),'small')
    rows=list(zip(['最近邻','线性','三次','网络'] if zh else ['Nearest','Linear','Cubic','Learned'],[d['metrics'][k]['mse'] for k in ['nearest','linear','cubic','learned']]))
    c.bars(rows,20,510 if mobile else 325,340 if mobile else 390,'相同中央区域的测试 MSE' if zh else 'Same-crop test MSE')
    c.line(d['training_loss'],50 if mobile else 505,850 if mobile else 375,290 if mobile else 365,160,'更新前的训练误差' if zh else 'Pre-update training loss',True)
    y=1110 if mobile else 640;c.text(20,y,'两张原图，相同观测' if zh else 'Two originals, one observation','section')
    for i,a in enumerate(d['ambiguity']):
        x=(20+185*i if i<2 else 140) if mobile else 20+155*i
        yy=(y+35 if i<2 else y+185) if mobile else y+35
        c.image(a,x,yy,120 if i<2 else 96)
        c.text(x,yy-8,(['相位 +','相位 −','块均值'] if zh else ['Phase +','Phase −','Block mean'])[i],'small')
    if not mobile:
        c.text(510,697,'两图块均值之差 = 0' if zh else 'Observation difference = 0')
        c.text(510,725,'相同观测不能唯一确定条纹相位。' if zh else 'The stripe phase is not identified.','small')
    c.text(20,h-20,'原创合成实验；非论文基准。' if zh else 'Original synthetic exercise; not a benchmark.','small')
    return c.end()

def restoration_figure(d,locale,mobile):
    zh=locale=='zh';w,h=(380,1680) if mobile else (920,1100)
    title='复原误差与数据残差，是两回事' if zh else 'Two different errors'
    c=Canvas(w,h,title,('原创合成留出实验。图像使用首张样本，指标汇总八张；仅显示灰度裁至零到一，计算保留原值。' if zh else d['scope']));c.text(20,33,title,'heading')
    c.text(20,58,'首张留出图；各项 MSE 汇总八张图' if zh else 'First held-out image; eight-image MSE.','small')
    labels=['干净目标','含噪观测','残差去噪','模糊含噪','二次先验','学习插件'] if zh else ['Clean target','Noisy input','Denoised','Blur + noise','Quadratic prior','Learned plug-in']
    columns=2 if mobile else 3
    for i,(a,label) in enumerate(zip(d['images'],labels)):
        x=20+(185 if mobile else 300)*(i%columns);y=95+190*(i//columns);c.text(x,y,label);c.image(a,x,y+14)
    note=665 if mobile else 475
    c.text(20,note,'灰度显示裁至[0,1]，指标使用原值。' if zh else ('Display clips; metrics use raw values.' if mobile else 'Display clips grayscale to [0,1]; metrics use raw values.'),'small')
    c.bars(list(zip(['含噪观测','去噪输出'] if zh else ['Noisy','Denoised'],[d['metrics'][k]['mse'] for k in ['noisy','denoised']])),20,note+40,340 if mobile else 390,'去噪：相对干净图的误差' if zh else 'Denoising: clean-target MSE')
    c.bars(list(zip(['模糊含噪','二次先验','学习插件'] if zh else ['Blur + noise','Quadratic','Plug-in'],[d['metrics'][k]['mse'] for k in ['blurred_noisy','quadratic_prior','learned_plugin']])),20 if mobile else 490,note+195 if mobile else note+40,340 if mobile else 390,'去模糊：相对干净图的误差' if zh else 'Deblurring: clean-target MSE')
    c.line(d['plugin_data_residual'],50 if mobile else 70,1165 if mobile else 805,290 if mobile else 360,160,'每次去噪后的数据残差' if zh else 'After-denoising data residual')
    y=1415 if mobile else 805;x=20 if mobile else 490
    c.text(x,y,'局部敏感度检查' if zh else 'Local sensitivity check','section')
    c.text(x,y+30,'独立零填充的 4×4 探针' if zh else 'Separate zero-padded 4×4 probe')
    c.text(x,y+60,('最大不对称量 ' if zh else 'Max asymmetry ')+f'{d["jacobian_asymmetry"]:.6f}')
    c.text(x,y+87,('雅可比谱范数 ' if zh else 'Jacobian norm ')+f'{d["jacobian_norm"]:.6f}')
    c.text(x,y+120,'不是全图雅可比或全局上界。' if zh else 'Not a full-image or global bound.','small')
    c.text(x,y+145,'不代表一般收敛保证。' if zh else 'No general convergence guarantee.','small')
    c.text(20,h-20,'原创合成实验；非论文基准。' if zh else 'Original synthetic exercise; not a benchmark.','small')
    return c.end()

if __name__=='__main__':
    for topic,make,render in [('super-resolution',sr_data,sr_figure),('image-restoration',restoration_data,restoration_figure)]:
        data=make();dest=ROOT/'public/examples/vision'/topic;dest.mkdir(parents=True,exist_ok=True)
        original=json.loads((ROOT/'editorial/pending-010/preflight-010w'/('sr-output.json' if topic=='super-resolution' else 'restoration-output.json')).read_text())
        for key,metrics in data['metrics'].items():
            if not equivalent(metrics,original[key]):raise ValueError(f'Actual metrics differ from recorded output: {topic}/{key}')
        path=dest/'data.json'
        if path.exists():
            previous=json.loads(path.read_text())
            if not equivalent(data,previous):raise ValueError('Existing figure data differs; preserve and investigate before replacing')
            data=previous
        else:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        for locale in ['en','zh']:
            for mobile in [False,True]:(dest/f'{locale}{"-mobile" if mobile else ""}.svg').write_text(render(data,locale,mobile))
        print(topic+': verified data and four responsive bilingual SVGs')
