"""Original 011g figures computed from exact bilingual MDX, with physical axes.

Default reads current drafts; --production requires real published files. Numeric
JSON is immutable. SVG redraws need fresh numeric, geometry and browser review.
"""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('drawing',ROOT/'scripts/render-language-task-examples.py')
drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing)
BLUE=drawing.BLUE;TEAL=drawing.TEAL;ORANGE=drawing.ORANGE;GRAY=drawing.GRAY
COLORS=[BLUE,TEAL,ORANGE,'#7c3aed','#a16207','#be185d']
TOPICS=('audio-signals','sampling-aliasing','stft','mel-spectrograms','mfcc')
def bi(en,zh):return dict(en=en,zh=zh)
def series(key,values,en,zh,color=BLUE):return dict(key=key,values=np.asarray(values).tolist(),label=bi(en,zh),color=color)
def plot(x,lines,domain,xlabel,ylabel):return dict(x=np.asarray(x).tolist(),series=lines,domain=domain,xlabel=xlabel,ylabel=ylabel)

def compute(topic,production=False):
    def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011g/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),metrics={},numbers={},plots={},grids={},scope='Original bounded synthetic calculations; no microphone, listener study or recognition benchmark.')
    r=d['result'];v=d['metrics'];n=d['numbers'];p=d['plots'];g=d['grids']
    if topic=='audio-signals':
        x=np.array(r['samples']);time=np.arange(len(x))/r['rate']*1000
        p['channels']=plot(time,[series('left',x,'Left','左'),series('right',-x,'Right','右',ORANGE)],[0,8,-.6,.6],bi('Time / ms','时间 / ms'),bi('Amplitude','幅度'))
        for key in ('tone','offset','mono_average'):v[key]=r[key]['rms'][0]
        n.update(dbfs=r['tone']['rms_dbfs'][0],variance=r['offset']['population_variance'][0],bytes=r['wav']['bytes'],endpoint_error=r['endpoint']['max_error'],saturated=r['endpoint']['saturated'])
    elif topic=='sampling-aliasing':
        time=np.arange(24)/r['rate']*1000
        p['alias']=plot(time,[series('high',m.tone(6500,count=24),'6500 Hz','6500 Hz'),series('low',m.tone(1500,count=24),'1500 Hz','1500 Hz',ORANGE)],[0,3,-1.1,1.1],bi('Time / ms','时间 / ms'),bi('Amplitude','幅度'))
        for mode in ('raw','filtered'):
            for frequency in ('500','1000'):v[mode+':'+frequency]=r['amplitudes'][mode][frequency]
        n.update(delay_ms=1000*r['filter_delay_samples']/r['rate'],alias_error=r['alias']['max_sample_difference'])
        p['decimated']=plot(np.arange(32)/r['decimated_rate']*1000,[series('raw',r['raw'][:32],'Direct','直接抽取',ORANGE),series('filtered',r['filtered'][:32],'Filtered','先滤波',BLUE)],[0,8,-1.7,1.7],bi('Time / ms','时间 / ms'),bi('Amplitude','幅度'))
    elif topic=='stft':
        g['spectrum']=dict(values=np.array(r['magnitude']).T.tolist(),rows=r['frequencies'],columns=[v*1000 for v in r['centers']],flip=True,signed=False,xlabel=bi('Frame center / ms','帧中心 / ms'),ylabel=bi('Frequency / Hz','频率 / Hz'))
        p['coverage']=plot(np.arange(len(r['denominator'])),[series('denominator',r['denominator'],'Padded denominator','填充后的分母')],[0,127,0,2],bi('Original sample n','原样本 n'),bi('Sum of squared windows','平方窗之和'))
        # Distinct frequency vectors must stay explicit; do not space old bins by dense indices.
        short=np.array(r['zero_padding']['short_magnitude']);dense=np.array(r['zero_padding']['dense_magnitude'])
        d['padding_old_points']=dict(x=(np.arange(len(short))*250).tolist(),values=short.tolist())
        p['padding']=plot(np.arange(len(dense))*62.5,[series('dense',dense,'128 FFT points','128点FFT')],[0,4000,0,9],bi('Frequency / Hz','频率 / Hz'),bi('Raw FFT magnitude','原始FFT幅度'))
        n.update(inverse_error=r['max_reconstruction_error'],lost_first=r['unpadded_first_input'],old_bins_error=r['zero_padding']['old_bins_error'])
    elif topic=='mel-spectrograms':
        edges=np.array(r['edges_slaney']);p['edges']=plot(np.arange(len(edges)),[series('slaney',edges,'Slaney','Slaney'),series('htk',r['edges_htk'],'HTK','HTK',ORANGE)],[0,len(edges)-1,0,4000],bi('Boundary index','边界索引'),bi('Frequency / Hz','频率 / Hz'))
        filters=np.array(r['filters']);p['filters']=plot(r['bins'],[series('band'+str(i),row,'Band '+str(i),'频带'+str(i),COLORS[i]) for i,row in enumerate(filters)],[0,4000,0,float(filters.max()*1.1)],bi('Frequency / Hz','频率 / Hz'),bi('Area weight / 1 Hz','面积权重 / 1 Hz'))
        a=np.array(r['collision']['first']);b=np.array(r['collision']['second']);changed=np.flatnonzero(a!=b);select=np.arange(max(0,changed[0]-1),min(len(a),changed[-1]+2))
        p['collision']=plot(np.array(r['bins'])[select],[series('first',a[select],'Spectrum 1','频谱1'),series('second',b[select],'Spectrum 2','频谱2',ORANGE)],[float(r['bins'][select[0]]),float(r['bins'][select[-1]]),.5,1.5],bi('Frequency / Hz','频率 / Hz'),bi('Discrete bin energy','离散频点能量'))
        n.update(energy=r['time_energy'],spectral_difference=r['collision']['spectrum_difference'],feature_difference=r['collision']['feature_difference'],silence=r['silence_db'][0])
    else:
        g['basis']=dict(values=r['basis'],rows=list(range(4)),columns=list(range(4)),flip=False,signed=True,xlabel=bi('Band index m','频带索引 m'),ylabel=bi('Coefficient k','系数 k'))
        z=np.log(np.array(r['mel_power']));back=np.array(r['reconstructed_log'])
        p['projection']=plot(np.arange(4),[series('original',z[:,0],'Original log bands','原对数频带'),series('projected',back[:,0],'First 2 coefficients','只留前2项',ORANGE)],[0,3,-.1,2.2],bi('Band index m','频带索引 m'),bi('Log value / natural log','对数值 / 自然log'))
        v['error']=r['truncation_error_energy'];v['discarded']=r['discarded_coefficient_energy']
        p['gain']=plot(np.arange(4),[series('shift',np.array(r['gain_shift'])[:,0],'Power multiplied by 4','功率乘4')],[0,3,-.15,3],bi('Coefficient k','系数 k'),bi('Change in coefficient','系数变化'))
        p['lifter']=plot(np.arange(4),[series('weights',r['lifter2'],'Lifter L = 2','Lifter L = 2',ORANGE)],[0,3,-.1,2.2],bi('Coefficient k','系数 k'),bi('Lifter weight','Lifter权重'))
        low=np.array([[1e-14],[1e-10]]);d['floor_counterexample']=dict(power=low.tolist(),shift=(m.transform(4*low)['features']-m.transform(low)['features']).tolist())
        n.update(inverse_error=r['full_inverse_error'],c0_shift=r['expected_c0_shift'],higher_floor=d['floor_counterexample']['shift'][1][0],offdiag=r['max_offdiagonal_covariance'])
    return drawing.drawing.clean(d)

class AudioFigure(drawing.Figure):
    def __init__(self,w,title,zh):
        super().__init__(w,title,zh)
        self.parts[1]=self.parts[1].replace('正文程序计算的教学例子；不是语料评测。','正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。').replace('Computed from the article program; not a corpus benchmark.','Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.')
    def chart(self,key,record,old=None):
        lang='zh' if self.zh else 'en'
        self.para(record['ylabel'][lang])
        x0=64.;y0=self.y;ww=self.w-90.;hh=126.;xmin,xmax,ymin,ymax=record['domain']
        if not xmin<xmax or not ymin<ymax:raise ValueError('Nondegenerate axes required')
        def xy(x,y):return x0+(x-xmin)/(xmax-xmin)*ww,y0+hh-(y-ymin)/(ymax-ymin)*hh
        self.line(x0,y0,x0,y0+hh);self.line(x0,y0+hh,x0+ww,y0+hh)
        if ymin<0<ymax:self.line(x0,xy(xmin,0)[1],x0+ww,xy(xmin,0)[1])
        for y in (ymin,ymax):self.text(x0-8,xy(xmin,y)[1]+4,f'{y:.2g}','small','end')
        for x,anchor in ((xmin,'start'),(xmax,'end')):self.text(xy(x,ymin)[0],y0+hh+20,f'{x:g}','small',anchor)
        for line in record['series']:
            values=line['values'];xs=record['x']
            if len(xs)!=len(values) or len(xs)<2:raise ValueError('Matched sample positions required')
            if not np.isfinite(values).all() or not all(xmin<=x<=xmax for x in xs) or not all(ymin-1e-12<=y<=ymax+1e-12 for y in values):raise ValueError('Plot sample outside declared domain: '+key)
            points=' '.join(f'{a:.8f},{b:.8f}' for a,b in map(lambda p:xy(*p),zip(xs,values)))
            self.parts.append(f'<polyline points="{points}" fill="none" stroke="{line["color"]}" stroke-width="2" data-plot="{key}" data-series="{line["key"]}" data-x="{x0}" data-y="{y0}" data-width="{ww}" data-height="{hh}"/>')
            if len(xs)<=65:
                for i,(x,y) in enumerate(zip(xs,values)):
                    a,b=xy(x,y);self.parts.append(f'<circle cx="{a:.8f}" cy="{b:.8f}" r="2" fill="{line["color"]}" data-point="{key}:{line["key"]}" data-index="{i}"/>')
        if old:
            for i,(x,y) in enumerate(zip(old['x'],old['values'])):
                a,b=xy(x,y);self.parts.append(f'<circle cx="{a:.8f}" cy="{b:.8f}" r="3.3" fill="white" stroke="{ORANGE}" stroke-width="1.5" data-old-bin="{i}"/>')
        self.y+=hh+43;self.para(record['xlabel'][lang])
        for line in record['series']:
            self.parts.append(f'<rect x="20" y="{self.y-9}" width="12" height="6" fill="{line["color"]}"/>');self.text(40,self.y,line['label'][lang],'small');self.y+=20
        self.y+=8
    def grid(self,key,record):
        lang='zh' if self.zh else 'en';a=np.array(record['values']);rows,cols=a.shape
        self.para(record['ylabel'][lang]);x0=64.;y0=self.y;ww=self.w-90.;hh=136.;cw=ww/cols;ch=hh/rows;maximum=float(np.max(abs(a))) or 1
        for i in range(rows):
            for j in range(cols):
                value=float(a[i,j]);top=y0+(rows-1-i if record['flip'] else i)*ch
                opacity=abs(value)/maximum;color=ORANGE if value<0 else BLUE
                self.parts.append(f'<rect x="{x0+j*cw:.8f}" y="{top:.8f}" width="{cw:.8f}" height="{ch:.8f}" fill="{color}" fill-opacity="{opacity:.12f}" data-grid="{key}" data-row="{i}" data-column="{j}" data-value="{value}" data-maximum="{maximum}" data-left="{x0}" data-top="{y0}" data-total-width="{ww}" data-total-height="{hh}"/>')
                if rows<=4 and cols<=4:self.text(x0+(j+.5)*cw,top+ch*.55,f'{value:.3f}','mono','middle',f'data-cell-label="{key}:{i}:{j}" style="fill:{"white" if opacity>.6 else "#172b4d"}"')
        for i in ([0,rows//2,rows-1] if rows>4 else range(rows)):
            top=y0+(rows-1-i if record['flip'] else i)*ch;self.text(x0-8,top+ch/2+4,f'{record["rows"][i]:g}','small','end')
        for j in ([0,cols-1] if cols>4 else range(cols)):
            self.text(x0+(j+.5)*cw,y0+hh+21,f'{record["columns"][j]:g}','small','middle')
        self.y+=hh+44;self.para(record['xlabel'][lang])
        self.para(self.choose('Color magnitude: 0 to ','颜色绝对值：0至')+f'{maximum:.6f}',attrs=f'data-grid-scale="{key}"')
        if record['signed']:self.para(self.choose('Blue positive; orange negative.','蓝色为正，橙色为负。'))
    def number(self,d,key,en,zh):self.para(self.choose(en,zh)+f': {d["numbers"][key]:.8g}','mono',f'data-number="{key}"')

def render(topic,d,zh,mobile):
    titles={'audio-signals':('Two channels, zero mix','两个声道，混成零'),'sampling-aliasing':('A high tone folds down','高频怎样折下来'),'stft':('Time, frequency, coverage','时间、频率与覆盖'),'mel-spectrograms':('Fewer bands, lost detail','频带减少，细节丢失'),'mfcc':('What coefficients retain','系数保留了什么')}
    c=AudioFigure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;r=d['result'];v=d['metrics'];n=lambda k,en,cn:c.number(d,k,en,cn)
    def chart(key):c.chart(key,d['plots'][key],d.get('padding_old_points') if key=='padding' else None)
    if topic=='audio-signals':
        c.para(t('Synthetic 500 Hz sine; 64 frames at 8 kHz. Dots are samples, lines only connect them.','合成500Hz正弦；8kHz、64帧。点是样本，连线仅连接采样点。'))
        chart('channels');c.para(t('Opposite signs cancel under samplewise averaging.','逐样本平均时，相反符号抵消。'))
        c.heading('RMS includes DC','RMS也包含直流')
        for key,en,cn,color in [('tone','Sine','正弦',BLUE),('offset','Sine + 0.2 DC','正弦加0.2直流',TEAL),('mono_average','Stereo average','两声道平均',ORANGE)]:c.metric(t(en,cn),v[key],.6,key,color)
        c.para(t('RMS amplitude scale 0–0.6; not loudness.','RMS幅度标尺0—0.6，不是感知响度。'));n('variance','Variance with DC','加直流后的方差');n('dbfs','Sine RMS dBFS','正弦RMS dBFS')
        c.para(t('Population variance uses N. RMS dBFS references amplitude 1, not physical sound pressure.','总体方差分母为N；RMS dBFS参考幅度1，不是物理声压。'))
        c.heading('The positive endpoint clips','正端点需要截断');c.para('PCM16: +1 → 32767 / 32768','mono');n('endpoint_error','Endpoint error','正端点误差');n('saturated','Saturated endpoint','饱和端点数');n('bytes','Encoded WAV bytes','实际WAV字节数')
        c.para(t('64 stereo frames: 256 data bytes + this writer’s 44-byte header. Other WAV headers can differ.','64帧双通道：256数据字节，加本例44字节头；其他WAV文件头可不同。'))
    elif topic=='sampling-aliasing':
        c.para(t('At 8 kHz, both zero-phase cosines produce the same samples. Their lines overlap.','8kHz采样时，两个零相位余弦产生相同样本；两条线重叠。'))
        chart('alias');n('alias_error','Maximum sample difference','最大样本差')
        c.heading('Before reducing to 4 kHz','降到4kHz之前')
        for mode,en,cn,color in [('raw','Direct','直接抽取',ORANGE),('filtered','Prefiltered','预先滤波',BLUE)]:
            for hz in ('500','1000'):c.metric(t(en,cn)+' / '+hz+' Hz',v[mode+':'+hz],1.1,mode+':'+hz,color)
        c.para(t('Amplitude scale 0–1.1. The 3 kHz input folds to 1 kHz; filtering leaves a small residual.','幅度标尺0—1.1；原3kHz折到1kHz，滤波后仍有小残留。'))
        chart('decimated');n('delay_ms','Causal delay / ms','因果延迟 / ms')
        c.para(t('63-tap FIR, cutoff 1.5 kHz. Centered periodic boundaries here; causal group delay is 31 input samples.','63抽头FIR，截止1.5kHz。本例居中周期边界；因果群延迟为31输入样本。'))
    elif topic=='stft':
        c.para(t('128 samples at 8 kHz: 500 Hz, then 2 kHz. Window 32, hop 8, padded, raw magnitude.','8kHz、128点：先500Hz后2kHz。窗32、步长8、带填充，显示原始幅度。'))
        c.grid('spectrum',d['grids']['spectrum']);c.para(t('Each cell is one frame/bin. Edge frames include padding; color does not encode phase.','每格为一帧/频点；边缘帧含填充，颜色不编码相位。'))
        c.heading('Reconstruction needs coverage','重建需要覆盖');chart('coverage');n('inverse_error','Maximum inverse error','最大重建误差');n('lost_first','Unpadded first input','未填充的首点值')
        c.para(t('Without padding, sample 0 has denominator 0 and is lost. A longer FFT does not fix this.','无填充时，样本0分母为0而丢失；更长FFT不能修复。'))
        c.heading('Same window, denser grid','同一窗段，更密格点');chart('padding');n('old_bins_error','Old complex-bin error','旧复数频点误差')
        c.para(t('Orange circles: original 32-point FFT bins. Blue: padded 128-point FFT. 250 to 62.5 Hz spacing; observation remains 4 ms.','橙圈为原32点FFT频点，蓝线为补零128点FFT。格距250变62.5Hz，观察时长仍为4ms。'))
    elif topic=='mel-spectrograms':
        c.para(t('8 kHz, 128 FFT points, 6 bands. Uniform Mel spacing maps to nonuniform Hz edges.','8kHz、128点FFT、6频带。等Mel间距变为不等Hz边界。'))
        chart('edges');c.heading('Area-normalized filters','面积归一化滤组');chart('filters');n('energy','Input discrete energy','输入离散能量')
        c.para(t('These weights are not an energy-conserving partition or discrete row-sum normalization.','这些权重不是能量守恒分割，也不是离散行和归一化。'))
        c.heading('Different spectra, same features','不同频谱，相同特征');chart('collision');n('spectral_difference','Max spectrum difference','最大谱差');n('feature_difference','Max feature difference','最大特征差');n('silence','Silent log feature','静音对数特征')
        c.para(t('Zoomed bins; only three supported bins change. Bv = 0. Fixed reference 1 and floor 1e-12 make silence −120.','放大部分频点；只改三个受支持频点，Bv=0。固定参考1、地板1e-12，静音为−120。'))
    else:
        c.para(t('Four Mel bands, natural log, orthonormal DCT-II. Rows are cosine basis directions.','四个Mel频带、自然log、正交DCT-II；每行为一个余弦基方向。'))
        c.grid('basis',d['grids']['basis']);c.heading('Discarded directions cost energy','丢弃方向会产生误差');chart('projection')
        for key,en,cn in [('error','Log-domain error energy','对数域误差能量'),('discarded','Discarded coefficient energy','丢弃系数能量')]:c.metric(t(en,cn),v[key],4,key)
        c.para(t('Scale 0–4; energies sum over all three frames. The curve above shows frame 0 only.','标尺0—4；能量对三帧求和，上方曲线仅显示第0帧。'));n('inverse_error','Full DCT inverse error','完整DCT逆变换误差')
        c.heading('Gain and the floor','增益与地板');chart('gain');n('c0_shift','Coefficient 0 change','第0系数变化');n('higher_floor','With floor: c1 change','地板介入时c1变化')
        c.para(t('Main curve: no floor intervention. Counterexample powers [1e-14, 1e-10], floor 1e-12; multiplying by 4 also changes c1.','主曲线无地板介入。反例功率[1e-14,1e-10]、地板1e-12；乘4也改变c1。'))
        c.heading('A zero lifter erases a value','零lifter权重抹去一个值');chart('lifter');n('offdiag','Max off-diagonal covariance','最大非对角协方差')
        c.para(t('Zero weight prevents inversion. An orthogonal DCT also does not guarantee independent data. Full DCT recovers log-Mel, not audio phase.','零权重使逆变换失效；正交DCT也不保证数据独立。完整DCT仅恢复log-Mel，不恢复音频相位。'))
    c.para(t('Synthetic calculations; assumptions and exercises are in the article.','合成计算；假设和练习见正文。'))
    return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        d=compute(topic,args.production);folder=ROOT/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            if not drawing.drawing.equivalent(d,json.loads(path.read_text())):raise ValueError('Preserve changed numerical data before regeneration: '+str(path))
        else:
            with path.open('x') as out:json.dump(d,out,ensure_ascii=False,indent=2,allow_nan=False);out.write('\n')
        for lang in ('en','zh'):
            for mobile in (False,True):(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
        print(topic+': four computed SVGs')
if __name__=='__main__':main()
