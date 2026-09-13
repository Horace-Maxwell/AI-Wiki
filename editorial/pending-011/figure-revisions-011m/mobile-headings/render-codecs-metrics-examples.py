"""Compute original 011m SVGs from actual MDX; retain first numeric snapshot."""
from pathlib import Path
import argparse,hashlib,html,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_drawing',R/'scripts/render-audio-foundations-examples.py');audio=importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)
BLUE,TEAL,ORANGE=audio.BLUE,audio.TEAL,audio.ORANGE
bi,plot,series=audio.bi,audio.plot,audio.series
TOPICS=('neural-audio-codecs','speech-metrics')
def bars(labels,values,domain,unit,colors=None):
    return dict(labels=labels,values=list(values),domain=domain,unit=unit,colors=colors or [BLUE]*len(values))
def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011m/{topic}/{lang}.mdx')
    code=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ['en','zh']]
    if len(code[0])!=1 or code[0]!=code[1]:raise ValueError('Exact bilingual program required')
    source=code[0][0]+'\n';m=types.ModuleType(topic);exec(compile(source,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(source.encode()).hexdigest(),result=m.demo(),numbers={},plots={},grids={},bars={},scope='Original synthetic computations from actual MDX; no full codec, STOI, DNSMOS or human listening benchmark.')
    r=d['result'];n=d['numbers'];p=d['plots'];g=d['grids'];b=d['bars']
    if topic=='neural-audio-codecs':
        p['wave']=plot(range(64),[series('original',r['original'][:64],'Input / synthetic waveform','输入 / 合成波形'),series('decoded',r['rates']['2']['waveform'][:64],'Decoded / two layers','解码 / 两层',TEAL)],[0,63,-1,1],bi('Sample index / first 64 at 8 kHz','样本索引 / 8kHz下前64点'),bi('Normalized amplitude','归一化幅度'))
        codes=np.array(r['rates']['2']['codes'])[:8];g['codes']=dict(values=codes.tolist(),rows=list(range(8)),columns=[1,2],flip=False,signed=False,xlabel=bi('Quantizer layer / 1 or 2','量化层 / 1或2'),ylabel=bi('Block index / first 8; colors encode IDs 0–3','块索引 / 前8块；颜色表示编号0—3'))
        p['loss']=plot(range(0,251,10),[series('mse',r['training']['history'],'Reconstruction MSE','重建MSE')],[0,250,0,.2],bi('Training update / every tenth step','训练步数 / 每10步取点'),bi('Mean squared sample error','采样点均方误差'))
        b['packet']=bars([bi('One layer: payload','单层：负载'),bi('Two layers: payload','双层：负载'),bi('Header / either packet','包头 / 两种包相同')],[r['rates']['1']['payload_bits']/8,r['rates']['2']['payload_bits']/8,r['protocol']['header_bytes']],[0,20],bi('Bytes / model excluded','字节 / 不含模型'),[BLUE,TEAL,ORANGE])
        b['rates']=bars([bi('One layer: nominal','单层：名义'),bi('One layer: packet','单层：含头包率'),bi('Two layers: nominal','双层：名义'),bi('Two layers: packet','双层：含头包率')],[r['rates']['1']['nominal_bps']/1000,r['rates']['1']['packet_bps']/1000,r['rates']['2']['nominal_bps']/1000,r['rates']['2']['packet_bps']/1000],[0,16],bi('kbps / 128 samples = 16 ms','kbps / 128点 = 16毫秒'),[BLUE,BLUE,TEAL,TEAL])
        b['latent']=bars([bi('After layer 1','第一层后'),bi('After layer 2','第二层后')],r['latent_vs_decoded']['latent_mse'],[0,.6],bi('Latent residual MSE','潜空间残差MSE'),[BLUE,TEAL])
        b['decoded']=bars([bi('After layer 1','第一层后'),bi('After layer 2','第二层后')],r['latent_vs_decoded']['decoded_mse'],[0,14],bi('Decoded MSE / second coordinate x10','解码MSE / 第二维放大10倍'),[BLUE,ORANGE])
        n.update(first=r['training']['first'],last=r['training']['last'],model_bytes=r['protocol']['model_bytes'],packet1=r['rates']['1']['packet_bytes'],packet2=r['rates']['2']['packet_bytes'])
    else:
        s=r['corpus']['summary'];b['ranking']=bars([bi('Pooled: A','按词汇总：A'),bi('Pooled: B','按词汇总：B'),bi('Macro: A','逐句平均：A'),bi('Macro: B','逐句平均：B')],[s['a']['pooled_wer'],s['b']['pooled_wer'],s['a']['macro_wer'],s['b']['macro_wer']],[0,.6],bi('WER / edits per reference word','WER / 每参考词编辑数'),[BLUE,TEAL,BLUE,TEAL])
        b['bootstrap']=bars([bi('S1 / S1','S1 / S1'),bi('S1 / S2','S1 / S2'),bi('S2 / S1','S2 / S1'),bi('S2 / S2','S2 / S2')],r['bootstrap']['differences'],[-1,1],bi('A minus B / pooled WER difference','A减B / 汇总WER差'),[ORANGE,BLUE,BLUE,BLUE])
        p['envelope']=plot(range(4),[series('clean',[1,2,3,4],'Reference x','参考x'),series('gain',[2,4,6,8],'Processed 2x','处理后2x',TEAL),series('reverse',[4,3,2,1],'Reversed envelope','反序包络',ORANGE)],[0,3,0,8],bi('Envelope frame index / supplied window','包络帧索引 / 给定窗口'),bi('Envelope amplitude / arbitrary units','包络幅度 / 任意单位'))
        b['correlation']=bars([bi('x against x','x与x'),bi('x against 2x','x与2x'),bi('x against reversed','x与反序')],[r['envelope_cases'][k]['score'] for k in ['same','gain','reversed']],[-1,1],bi('Centered correlation after normalization','归一化后的中心化相关'),[BLUE,TEAL,ORANGE])
        b['ratings']=bars([bi('SIG / speech','SIG / 语音'),bi('BAK / background','BAK / 背景'),bi('OVRL / overall','OVRL / 总体')],r['ratings']['paired_mean_delta'],[-1,1],bi('A minus B / invented rating points','A减B / 虚构评分点数'),[ORANGE,TEAL,ORANGE])
        n.update(reference_words=r['corpus']['reference_words'],ser=s['a']['sentence_error_rate'],observed=r['bootstrap']['observed_delta'],ci_low=r['bootstrap']['percentile_95'][0],ci_high=r['bootstrap']['percentile_95'][1],speaker_replicates=r['bootstrap']['replicates'],listener_replicates=r['ratings']['replicates'])
    return audio.drawing.drawing.clean(d)

def draw_bars(c,key,record):
    lang='zh' if c.zh else 'en';lo,hi=record['domain'];left=36;right=c.w-30;width=right-left
    if not lo<=0<=hi or lo>=hi:raise ValueError('Bars require nondegenerate zero-inclusive axes')
    c.para(record['unit'][lang]);zero=left+(0-lo)/(hi-lo)*width
    for i,(label,value,color) in enumerate(zip(record['labels'],record['values'],record['colors'])):
        if not np.isfinite(value) or not lo<=value<=hi:raise ValueError('Bar out of range')
        c.para(label[lang]+f': {value:.6g}','mono',f'data-bar-label="{key}:{i}"')
        y=c.y;end=left+(value-lo)/(hi-lo)*width
        c.line(left,y+8,right,y+8);c.line(zero,y-3,zero,y+20)
        c.parts.append(f'<rect x="{min(zero,end):.8f}" y="{y:.8f}" width="{abs(end-zero):.8f}" height="16" fill="{color}" data-bar="{key}" data-index="{i}" data-value="{value}" data-left="{left}" data-width="{width}" data-min="{lo}" data-max="{hi}"/>')
        c.y+=27
    c.text(left,c.y,f'{lo:g}','small','start');c.text(right,c.y,f'{hi:g}','small','end');c.y+=25

def render(topic,d,zh,mobile):
    title={'neural-audio-codecs':('From indices to packets','从编号到压缩包'),'speech-metrics':('What does the score count?','这个分数在数什么？')}
    c=audio.AudioFigure(360 if mobile else 640,title[topic][zh],zh);t=c.choose
    def para(en,cn):c.para(t(en,cn))
    def number(k,en,cn):c.number(d,k,en,cn)
    def bar(k):draw_bars(c,k,d['bars'][k])
    if topic=='neural-audio-codecs':
        para('128 synthetic samples, 8 kHz; four samples per block, two latent coordinates and two four-entry codebooks.','128点合成波形、8kHz；每块4点、二维潜变量、两层4项码本。')
        c.heading('Encode and decode','编码与解码');c.chart('wave',d['plots']['wave']);c.grid('codes',d['grids']['codes'])
        para('Indices are category IDs, not amplitudes. Zero ID is white; deeper blue means a larger ID, not better sound.','索引是类别编号，不是幅度。0号为白色；更深蓝只表示编号较大，不表示声音更好。')
        c.heading('Training need not descend every step','训练不必每步下降');c.chart('loss',d['plots']['loss']);number('first','Initial MSE','初始MSE');number('last','Final MSE','最终MSE')
        para('250 alternating updates; only the two-layer path is trained. Same-signal fitting, no held-out speech.','250次交替更新，只训练双层路径；同信号拟合，没有留出语音。')
        c.heading('Count the bytes','数清字节');bar('packet');number('packet1','One-layer packet / bytes','单层包 / 字节');number('packet2','Two-layer packet / bytes','双层包 / 字节');bar('rates');number('model_bytes','Shared model / separate bytes','共享模型 / 包外字节')
        para('The 192-byte decoder and codebooks are obtained separately. Rates exclude model distribution and transport overhead.','192字节解码器和码本另行取得。这里的率不含模型分发与传输层开销。')
        c.heading('Closer latent, worse decoded error','潜变量更近，解码误差更大');bar('latent');bar('decoded')
        para('Separate counterexample: residual [1,0] becomes [0.2,-0.5]; decoder diag(1,10) amplifies the second error. Different MSE spaces use different scales.','独立反例：残差[1,0]变为[0.2,-0.5]，解码器diag(1,10)放大第二维误差。两种MSE空间采用不同标尺。')
    else:
        para('Invented test: one-word sentence A wrong/B right; nine-word sentence A right/B three edits.','虚构测试：1词短句A错/B对；9词长句A对/B错3词。')
        c.heading('Aggregation reverses the ranking','聚合方式让排名反转');bar('ranking');number('reference_words','Reference words','参考词数');number('ser','SER / both systems','SER / 两系统相同')
        para('Pooled weights reference words; macro weights nonempty sentences equally. Smaller WER is better under that protocol.','pooled按参考词加权，macro对非空参考句等权。各自协议下WER越小越好。')
        c.heading('Keep speakers and system pairs together','保留说话人簇和系统配对');bar('bootstrap');number('speaker_replicates','Speaker resamples','说话人重采样数');number('observed','Observed A minus B','观测A减B');number('ci_low','95% percentile / lower','95%百分位 / 下界');number('ci_high','95% percentile / upper','95%百分位 / 上界')
        para('Four equally likely ordered draws, two speakers, linear percentile interpolation. The interval crosses zero; this is not proof of equivalence or coverage.','两个说话人、四个等概率有序抽样，线性分位插值。区间跨0，不是等效或覆盖率证明。')
        c.heading('Gain is normalized away','增益被归一化消除');c.chart('envelope',d['plots']['envelope']);bar('correlation')
        para('Silence: undefined energy ratio. Constant envelope: undefined centered correlation. Neither receives an invented numeric score.','静音：能量比无定义。常量包络：中心化相关无定义。均不人为补成数值评分。')
        para('Only one supplied four-frame envelope; no resampling, STFT or complete STOI evaluation.','只有给定的4帧单包络，没有采样转换、STFT或完整STOI评测。')
        c.heading('Quiet background does not settle quality','背景安静不能决定总体质量');bar('ratings');number('listener_replicates','Paired listener resamples','配对听者重采样数')
        para('Three invented listeners, two fixed clips, separate dimensions. A gains background points but loses speech/overall points. No humans or DNSMOS model were used.','3名虚构听者、2个固定片段，维度分别报告。A的背景分更高，语音/总体分却更低；未使用真人或DNSMOS模型。')
    para('Computed from the complete article program; inspect assumptions and exercises in the text.','由正文完整程序实际计算；假设与练习见正文。');return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        current=compute(topic,args.production);folder=R/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            d=json.loads(path.read_text())
            if not audio.drawing.drawing.equivalent(current,d):raise ValueError('Preserve previous numeric snapshot')
        else:
            d=current
            with path.open('x') as out:json.dump(d,out,indent=2,ensure_ascii=False,allow_nan=False);out.write('\n')
        for lang in ['en','zh']:
            for mobile in [False,True]:(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
        print(topic+': four computed SVG variants')
if __name__=='__main__':main()
