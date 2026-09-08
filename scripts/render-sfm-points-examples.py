"""Render original numerical teaching figures from verified 010t programs.

Manual authoring tool, never called by the build. Existing data.json bytes are
preserved after numeric agreement; a changed computation requires review first.
The SVGs use only original coordinates, losses and metrics, not source figures.
"""
from pathlib import Path
import html,json,math,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
PREP=ROOT/'editorial/pending-010/preflight-010t'
sys.path.insert(0,str(PREP))
import points,sfm
BLUE='#2463eb';INK='#253b5b';ORANGE='#b45309';PALE='#e2eafa';GRAY='#8293ab'


def compare(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for key in a:compare(a[key],b[key])
    elif isinstance(a,(list,tuple)):
        assert isinstance(b,(list,tuple))
        assert len(a)==len(b)
        for x,y in zip(a,b):compare(x,y)
    elif isinstance(a,float):assert math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b)
    else:assert a==b,(a,b)


def data_for(topic):
    if topic=='point-clouds':
        recorded=json.loads((PREP/'points-output.json').read_text());compare(points.demo(),recorded)
        model,_=points.train(points.dataset(24,17));test=points.dataset(16,29)
        x=test[0][0];critical=np.unique(np.argmax(np.tanh(x@model['w']+model['b']),axis=0))
        duplicated=points.normalize(np.r_[x,x[:1]])[0]
        return {'demo':recorded,'sphere':x.tolist(),'ellipsoid':test[1][0].tolist(),
                'critical_indices':critical.tolist(),'duplicate_renormalization_coordinate_change':float(np.linalg.norm(duplicated[:len(x)]-x))}
    recorded=json.loads((PREP/'sfm-output.json').read_text());compare(sfm.demo(),recorded)
    r,t,x,_,k=sfm.synthetic_scene();original=sfm.project(x,r[1],t[1],k);scaled=sfm.project(x*3,r[1],t[1]*3,k)
    return {'demo':recorded,'same_pixels_original':original.tolist(),'same_pixels_scaled':scaled.tolist(),
            'scale_factor':3,'scale_projection_max_difference':float(np.max(np.abs(original-scaled)))}


def render(topic,data,locale,mobile):
    pick=lambda zh,en:zh if locale=='zh' else en
    width,height=(360,1130) if mobile else (1000,700)
    title=pick('点的顺序与几何','Point order and geometry') if topic=='point-clouds' else pick('从对应到三维','From matches to 3D')
    desc=pick('由正文程序计算的合成数据图；不是实际扫描或论文榜单。','Synthetic data computed by the article program; not scans or benchmarks.')
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">',f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(desc)}</desc>',f'<rect width="100%" height="100%" rx="16" fill="#f5f8ff"/>','<g font-family="Arial, Helvetica, sans-serif">']
    def text(x,y,label,size=13,color=INK,weight=400):parts.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" fill="{color}" font-weight="{weight}">{html.escape(str(label))}</text>')
    def line(x,y,xx,yy,color=GRAY):parts.append(f'<line x1="{x:.3f}" y1="{y:.3f}" x2="{xx:.3f}" y2="{yy:.3f}" stroke="{color}" stroke-width="1"/>')
    def rect(x,y,w,h,color):parts.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{color}" rx="3"/>')
    def circle(x,y,color=BLUE,r=3,fill=True):parts.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{color if fill else "none"}" stroke="{color}"/>')
    def bar(x,y,label,value,maximum,number,color=BLUE):
        length=205 if mobile else 310
        text(x,y,label,12,weight=700);rect(x,y+9,length,13,PALE);rect(x,y+9,length*value/maximum,13,color);text(x+length+7,y+20,number,12)
    def curve(x,y,values):
        w=278 if mobile else 380;h=116;maximum=max(values);bottom=y+h
        line(x,bottom,x+w,bottom);line(x,y,x,bottom)
        coords=[(x+w*i/max(1,len(values)-1),bottom-h*v/maximum) for i,v in enumerate(values)]
        parts.append('<polyline fill="none" stroke="'+BLUE+'" stroke-width="2.5" points="'+' '.join(f'{a:.3f},{b:.3f}' for a,b in coords)+'"/>')
        text(x,y-8,f'{values[0]:.4f}',12);text(x+w-58,bottom-7,f'{values[-1]:.4f}',12)
        text(x,bottom+19,'1',11);text(x+w-28,bottom+19,str(len(values)),11)
    def heading(x,y,label):text(x,y,label,16 if mobile else 20,weight=700)
    text(20,36,title,18 if mobile else 25,weight=700)
    positions=[(24,82),(24,340),(24,598),(24,856)] if mobile else [(28,95),(524,95),(28,390),(524,390)]
    d=data['demo']
    if topic=='point-clouds':
        x,y=positions[0];heading(x,y,pick('1. 两类合成物体','1. Two synthetic classes'))
        for index,key in enumerate(['sphere','ellipsoid']):
            cx=x+(65 if mobile else 95)+index*(156 if mobile else 224);cy=y+96;scale=55 if mobile else 65
            for px,py,pz in data[key]:circle(cx+scale*px,cy-scale*py,BLUE if pz>0 else ORANGE)
            text(cx-(26 if mobile else 38),y+180,pick('球面' if index==0 else '椭球面','Sphere' if index==0 else 'Ellipsoid'),12)
        text(x,y+211,pick('XY：蓝 z > 0；橙 z ≤ 0','XY: blue z > 0; orange z <= 0'),12)
        x,y=positions[1];heading(x,y,pick('2. 联合训练损失','2. Joint training loss'))
        curve(x+12,y+38,d['training_losses']);text(x,y+212,pick('120 步的更新前损失','Loss before each of 120 steps'),12)
        x,y=positions[2];heading(x,y,pick('3. 基线也全部答对','3. Both classify correctly'))
        bar(x,y+40,pick('模型：16 个物体','Model: 16 objects'),d['test']['object_accuracy'],1,'100%')
        bar(x,y+97,pick('方差基线：16 个物体','Variance: 16 objects'),d['test']['axis_variance_baseline_accuracy'],1,'100%',ORANGE)
        text(x,y+164,pick('模型逐点标注：351 / 384','Model part labels: 351 / 384'),12)
        text(x,y+193,pick('逐点与整体指标分开报告','Part and object scores differ'),12)
        x,y=positions[3];heading(x,y,pick('4. 关键点的条件','4. Critical-point condition'))
        cx=x+(86 if mobile else 125);cy=y+95;scale=56
        for index,(px,py,pz) in enumerate(data['sphere']):circle(cx+scale*px,cy-scale*py,BLUE if index in data['critical_indices'] else '#c6d1e3',r=3.3)
        text(x+(180 if mobile else 265),y+75,pick('蓝点：9 / 24','Blue: 9 / 24'),12,weight=700)
        text(x+(180 if mobile else 265),y+104,pick('分类差 = 0','Score error = 0'),11)
        text(x,y+169,pick('保留原坐标；不重新归一化','Keep coordinates; no rescaling'),12)
        text(x,y+197,pick('重复后重归一化：坐标改变','Duplicate + normalize moves points'),11)
        text(x,y+219,pick('整体差值范数 = ','Total change norm = ')+f"{data['duplicate_renormalization_coordinate_change']:.6f}",11)
    else:
        x,y=positions[0];heading(x,y,pick('1. 放大三倍，投影相同','1. Triple size, same pixels'))
        a=np.array(data['same_pixels_original']);b=np.array(data['same_pixels_scaled']);low=a.min(axis=0)-10;high=a.max(axis=0)+10
        w=275 if mobile else 385;h=123
        for z in [a,b]:
            q=(z-low)/(high-low)
            for px,py in q:circle(x+12+w*px,y+30+h*py,BLUE if z is a else ORANGE,r=2.5 if z is a else 4.5,fill=z is a)
        text(x,y+185,pick('蓝点与橙圈：同一像素','Blue dots and rings coincide'),12)
        text(x,y+213,pick('两者都没有获得米制尺度','Neither has a measured scale'),12)
        x,y=positions[1];heading(x,y,pick('2. 24 条输入对应','2. 24 input matches'))
        bar(x,y+43,pick('保留并三角化','Kept and triangulated'),d['triangulated_points'],24,str(d['triangulated_points']))
        bar(x,y+104,pick('排除的错误对应','Injected errors removed'),d['corrupted_first_pair']-d['wrong_matches_retained'],24,'4',ORANGE)
        text(x,y+176,pick('第三视图缺失 3 次观测','3 missing third-view observations'),11)
        text(x,y+205,pick('总计 57 次二维观测','57 observed image points'),12)
        x,y=positions[2];heading(x,y,pick('3. 像素坐标 RMSE','3. Pixel-coordinate RMSE'))
        before=d['pixel_coordinate_rmse_before'];after=d['pixel_coordinate_rmse_after']
        bar(x,y+43,pick('联合优化前','Before refinement'),before,before,f'{before:.3f}')
        bar(x,y+104,pick('联合优化后','After refinement'),after,before,f'{after:.3f}')
        text(x,y+176,pick('114 个坐标；排除规范残差','114 coordinates; gauge excluded'),11)
        text(x,y+205,pick('单位：px；不是米制误差','Unit: px, not metric depth error'),11)
        x,y=positions[3];heading(x,y,pick('4. 接受的优化步骤','4. Accepted refinement steps'))
        curve(x+12,y+38,d['bundle_robust_losses']);text(x,y+212,pick('稳健目标；不显示被拒绝的步','Robust cost; rejected trials omitted'),11)
    text(20,height-18,pick('原创合成计算；完整条件见正文。','Original synthetic calculations; see conditions.'),10)
    parts.append('</g></svg>');return '\n'.join(parts)+'\n'


def main():
    for topic in ['point-clouds','structure-from-motion']:
        actual=data_for(topic);folder=ROOT/f'public/examples/vision/{topic}';folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():data=json.loads(path.read_text());compare(actual,data)
        else:
            path.write_text(json.dumps(actual,indent=2)+'\n');data=actual
        for locale in ['en','zh']:
            for mobile in [False,True]:(folder/(locale+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,data,locale,mobile))
    print('Eight original figures rendered; programs match recorded outputs; previous figure data preserved.')

if __name__=='__main__':main()
