"""Original augmentation/robustness figures computed from exact MDX programs.

Use --production after registration. Existing raw data is never overwritten on
numerical disagreement; matching stored bytes are retained. No benchmark assets.
"""
from pathlib import Path
import argparse,hashlib,html,json,math,re,types
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--production',action='store_true');args=parser.parse_args()

def model(topic):
    path=ROOT/(f'src/content/articles/en/{topic}.mdx' if args.production else f'editorial/pending-010/{topic}/en.mdx')
    blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
    if len(blocks)!=1:raise ValueError('Expected one complete program')
    code=blocks[0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__)
    return m,hashlib.sha256(code.encode()).hexdigest()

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
    def line(self,values,x,y,width,height,title,log=False,ylabel=None):
        values=np.array(values);v=np.log10(values) if log else values;lo=float(v.min());hi=float(v.max());span=hi-lo or 1
        self.text(x-30,y-44,title,'section')
        self.text(x-30,y-22,ylabel or ('log10 MSE' if log else 'MSE'),'small')
        for t in [0,.5,1]:
            level=lo+span*t;yy=y+height*(1-t);self.s.append(f'<path d="M{x} {yy} H{x+width}" stroke="#dce4ef"/>')
            self.text(x,yy-5,f'{level:.2f}' if log else f'{level:.2e}','small')
        points=' '.join(f'{x+width*i/(len(v)-1):.2f},{y+height*(hi-z)/span:.2f}' for i,z in enumerate(v))
        self.s.append(f'<polyline points="{points}" fill="none" stroke="#0891b2" stroke-width="2"/>')
        self.text(x,y+height+20,'1','small');self.text(x+width-35,y+height+20,str(len(v)),'small')
    def end(self):return '\n'.join(self.s+['</svg>'])+'\n'

def augmentation_data():
    m,sha=model('visual-data-augmentation');result=m.demo();original,y=m.dataset(40,11)
    image=original[0];mask=(image[:,:,0]>.5).astype(int);positions=np.argwhere(mask)
    top,left=positions.min(axis=0);bottom,right=positions.max(axis=0)+1;box=np.array([[left,top,right,bottom]],float)
    flipped,flipped_mask,flipped_box=m.flip_annotations(image,mask,box)
    views=[image,m.translate(original[:1],1,1)[0],np.rot90(image,axes=(0,1)),m.mixed_views(original[:1],np.random.default_rng(67))[0]]
    return {'programSHA256':sha,'scope':'Original synthetic bars. Views show first training source; test table uses80 images per condition. No original AugMix/RandAugment reproduction.',
            'images':[v[:,:,0].tolist() for v in views],'view_labels':[0,0,1,0],
            'modes':['none','shift','wrong90','right90','mixed'],'results':result['results'],
            'annotation':{'original':image[:,:,0].tolist(),'flipped':flipped[:,:,0].tolist(),'mask':mask.tolist(),'flipped_mask':flipped_mask.tolist(),'box':box[0].tolist(),'flipped_box':flipped_box[0].tolist()},
            'range':{'image_min':min(float(v.min()) for v in views),'image_max':max(float(v.max()) for v in views)}}


def robustness_data():
    m,sha=model('vision-robustness');result=m.demo();p,_=m.train(shift=True);x,y=m.dataset(80,29,spread=2)
    noisy=m.corruption(x,'noise',3,np.random.default_rng(43));best,attack=m.attack_pool(x,y,p)
    images=[x[0,:,:,0],noisy[0,:,:,0],best[0,:,:,0]];pred=[int(m.forward(a,p)[0][0].argmax()) for a in [x,noisy,best]]
    sequence_source,_=m.dataset(80,47);sequence=[m.translate(sequence_source,0,dx) for dx in [-2,-1,0,1,2]]
    return {'programSHA256':sha,'scope':'Original330-parameter classifier. First of80 position-varied test images; custom3x3 corruption grid. Sequence metric uses separate centered seed47 images. No certified robustness or ImageNet-C/P reproduction.',
            'images':[a.tolist() for a in images],'predictions':pred,'target':int(y[0]),'results':result['results'],
            'best_loss_trace':attack['best_loss_trace'],'candidate_count':attack['candidates_per_image'],'epsilon':result['epsilon_in_pixel_units'],
            'sequence_images':[v[0,:,:,0].tolist() for v in sequence],
            'calibration_bins':result['results']['shift_trained']['noisy_calibration']['nonempty_bins']}


def cell(c,x,y,width,height,value,color=True):
    # A fixed 0..1 color scale for accuracies only; ratio tables remain uncolored.
    if color:
        strength=float(np.clip(value,0,1));rgb=(round(239-190*strength),round(246-142*strength),round(255-20*strength))
        fill=f'rgb({rgb[0]},{rgb[1]},{rgb[2]})'
    else:fill='#e8eef7'
    c.s.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="3" fill="{fill}"/>')
    c.s.append(f'<text x="{x+width/2}" y="{y+height/2+4}" text-anchor="middle" style="font-size:12px;fill:{"white" if color and value>.65 else "#172b4d"}">{value:.4f}</text>')


def augmentation_figure(d,locale,mobile):
    zh=locale=='zh';width,height=(380,1260) if mobile else (920,720)
    title='变换图像，也核对答案' if zh else 'Transform images and targets'
    desc='第一张训练源图的不同视图、固定测试准确率与真实半开边界框翻转。' if zh else d['scope']
    c=Canvas(width,height,title,desc);c.text(20,33,title,'heading');c.text(20,58,'完整330参数模型 · 原创合成实验' if zh else '330 parameters · original synthetic data','small')
    labels=['原图：竖','平移：竖','旋转90°：横','混合：保留竖标签'] if zh else ['Original: V','Shift: V','90-degree turn: H','Mixed: label V']
    for i,(a,label) in enumerate(zip(d['images'],labels)):
        x=20+(185 if mobile else 225)*(i%2 if mobile else i);y=95+190*(i//2 if mobile else 0)
        c.text(x,y,label,'small');c.image(a,x,y+14)
    top=495 if mobile else 305;c.text(20,top,'同一设置，三种测试条件' if zh else 'Three fixed test conditions','section')
    c.text(20,top+23,'准确率 · 各80张图 · 深色更高' if zh else 'Accuracy · 80 images per condition','small')
    column_x=150 if mobile else 180;cw=65 if mobile else 100
    for j,label in enumerate(['居中','平移','旋转'] if zh else ['Center','Shift','Turn']):c.text(column_x+j*(cw+3)+5,top+52,label,'small')
    names=['不增强','平移','错误旋转标签','正确旋转标签','受限混合'] if zh else ['None','Translation','Wrong labels','Right labels','Mixed views']
    for i,(mode,label) in enumerate(zip(d['modes'],names)):
        yy=top+65+i*37;c.text(20,yy+20,label,'small')
        for j,key in enumerate(['clean','shifted','rotated_with_correct_labels']):cell(c,column_x+j*(cw+3),yy,cw,30,d['results'][mode][key]['accuracy'])
    note_y=top+279;c.text(20,note_y,'小训练损失，不能证明标签正确。' if zh else 'Small loss does not validate the labels.','small')
    c.text(20,note_y+22,'受限混合没有在平移测试中获胜。' if zh else 'Restricted mixing loses on shifted images.','small')
    y=875 if mobile else 620;c.text(20 if mobile else 520,y if mobile else 328,'边界框与像素中心，坐标不同' if zh else 'Box edges are not pixel centers','section')
    a=d['annotation']
    for i,(image,box) in enumerate([(a['original'],a['box']),(a['flipped'],a['flipped_box'])]):
        x=20+185*i if mobile else 520+185*i;yy=y+34 if mobile else 364
        c.text(x,yy-10,'原图' if zh and i==0 else '翻转' if zh else 'Original' if i==0 else 'Flipped','small');c.image(image,x,yy)
        x0,y0,x1,y1=box;c.s.append(f'<rect x="{x+x0*18}" y="{yy+y0*18}" width="{(x1-x0)*18}" height="{(y1-y0)*18}" fill="none" stroke="#f97316" stroke-width="3"/>')
        c.text(x,yy+166,str([int(v) for v in box]),'small')
    foot=y+242 if mobile else 580
    c.text(20 if mobile else 520,foot,'半开边缘：x₀ → W − x₁，x₁ → W − x₀' if zh else 'Edges: x0 → W − x1; x1 → W − x0','small')
    c.text(20 if mobile else 520,foot+24,'像素中心：j → W − 1 − j' if zh else 'Centers: j → W − 1 − j','small')
    c.text(20,height-20,'图示来自实际程序，不是论文基准。' if zh else 'Computed example, not a paper benchmark.','small')
    return c.end()


def robustness_figure(d,locale,mobile):
    zh=locale=='zh';width,height=(380,1570) if mobile else (920,1120)
    title='答对、稳定、抗攻击：分别测' if zh else 'What does the model survive?'
    desc='实际图像、明确条件下的性能、候选池最佳损失和独立含噪样本的置信度校准。' if zh else d['scope']
    c=Canvas(width,height,title,desc);c.text(20,33,title,'heading');c.text(20,58,'平移训练模型 · 首张测试图' if zh else 'Translation-trained model · first test image','small')
    labels=['干净图','噪声图','攻击候选'] if zh else ['Clean','Noise','Attack candidate']
    for i,(a,label) in enumerate(zip(d['images'],labels)):
        x=20+(115 if mobile else 290)*i;y=93;size=104 if mobile else 144
        c.text(x,y,label,'small');c.image(a,x,y+14,size)
        prediction=('竖' if d['predictions'][i]==0 else '横') if zh else ('V' if d['predictions'][i]==0 else 'H')
        c.text(x,y+size+36,('预测：' if zh else 'Pred: ')+prediction,'small')
    top=285 if mobile else 325;c.text(20,top,'同一模型，也有不同答案' if zh else 'One model, several evaluations','section')
    c.text(20,top+24,'数值以列标题和行条件为准' if zh else 'Read the condition with every value.','small')
    cx=220 if mobile else 345;cw=62 if mobile else 130
    c.text(cx+2,top+54,'居中训' if zh else 'Center','small');c.text(cx+cw+6,top+54,'平移训' if zh else 'Shift','small')
    rows=[('干净准确率','Clean accuracy',lambda r:r['clean_shifted_distribution']['accuracy']),('退化误差比值','Corruption ratio',lambda r:r['reference_normalized']['mean_ce']),('序列翻转概率','Sequence flips',lambda r:r['translation_flip_probability']),('FGSM准确率','FGSM accuracy',lambda r:r['attack']['fgsm_accuracy']),('全候选保持正确','Pool accuracy',lambda r:r['attack']['candidate_pool_robust_accuracy']),('含噪ECE','Noisy ECE',lambda r:r['noisy_calibration']['ece'])]
    for i,(z,e,value) in enumerate(rows):
        y=top+66+i*37;c.text(20,y+20,z if zh else e,'small')
        for j,key in enumerate(['center_trained','shift_trained']):cell(c,cx+j*(cw+4),y,cw,30,value(d['results'][key]),False)
    note=top+316;c.text(20,note,'序列使用独立居中图；比值不是概率。' if zh else 'Sequences use separate centered images.','small')
    c.text(20,note+22,'攻击预算 ε = 0.2，单位为原始像素值。' if zh else 'Attack epsilon = 0.2 in pixel units.','small')
    line_y=800 if mobile else 780;c.line(d['best_loss_trace'],50 if mobile else 60,line_y,290 if mobile else 355,145,'逐图最高损失的均值' if zh else 'Mean of per-image maxima',ylabel='交叉熵' if zh else 'Cross-entropy')
    c.text(20,line_y+194,'41候选；单调来自保留最大值。' if zh else '41 candidates; maxima make it monotone.','small')
    cal_y=1120 if mobile else 760;cal_x=50 if mobile else 565;size=245 if mobile else 205
    c.text(cal_x-30,cal_y-40,'含噪置信度与正确率' if zh else 'Noisy confidence vs accuracy','section')
    c.text(cal_x-30,cal_y-18,'平移模型 · 点面积随桶样本数变化' if zh else 'Shift model · circle area tracks bin count','small')
    c.s.append(f'<rect x="{cal_x}" y="{cal_y}" width="{size}" height="{size}" fill="none" stroke="#94a3b8"/>')
    c.s.append(f'<path d="M{cal_x} {cal_y+size} L{cal_x+size} {cal_y}" stroke="#94a3b8" stroke-dasharray="5 4"/>')
    for row in d['calibration_bins']:
        x=cal_x+size*row['confidence'];y=cal_y+size*(1-row['accuracy']);radius=12*math.sqrt(row['count']/80)
        c.s.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius:.3f}" fill="#2563eb" opacity=".7"/>')
    c.text(cal_x-18,cal_y+size+5,'0','small');c.text(cal_x-18,cal_y+5,'1','small');c.text(cal_x+size-5,cal_y+size+20,'1','small')
    c.text(cal_x+size/2-35,cal_y+size+23,'置信度 →' if zh else 'Confidence →','small')
    c.text(cal_x-30,cal_y+size+52,'纵轴为准确率；虚线表示相等。' if zh else 'Vertical: accuracy. Dashed: equality.','small')
    c.text(20,height-20,'有限候选池不是鲁棒性证书。' if zh else 'A finite candidate pool is not a certificate.','small')
    return c.end()


if __name__=='__main__':
    for topic,compute,render,output in [('visual-data-augmentation',augmentation_data,augmentation_figure,'augmentation-output.json'),('vision-robustness',robustness_data,robustness_figure,'robustness-output.json')]:
        data=compute();record=json.loads((ROOT/'editorial/pending-010/preflight-010x'/output).read_text())
        if not equivalent(data['results'],record['results']):raise ValueError('Figure metrics disagree with original program output')
        dest=ROOT/'public/examples/vision'/topic;dest.mkdir(parents=True,exist_ok=True);path=dest/'data.json'
        if path.exists():
            previous=json.loads(path.read_text())
            if not equivalent(data,previous):raise ValueError('Existing data differs: preserve and investigate')
            data=previous
        else:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        for locale in ['en','zh']:
            for mobile in [False,True]:(dest/f'{locale}{"-mobile" if mobile else ""}.svg').write_text(render(data,locale,mobile))
        print(topic+': actual data checked; four bilingual responsive figures rendered')
