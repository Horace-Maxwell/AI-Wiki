"""Compute 011j figures from exact bilingual MDX, with physically scaled intervals."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_drawing',R/'scripts/render-audio-foundations-examples.py')
audio=importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)
BLUE,TEAL,ORANGE=audio.BLUE,audio.TEAL,audio.ORANGE
bi,plot,series=audio.bi,audio.plot,audio.series
TOPICS=('speaker-recognition','speaker-diarization','voice-activity-detection')
def grid(a,xen,xzh,yen,yzh):
    a=np.asarray(a)
    return dict(values=a.tolist(),rows=list(range(a.shape[0])),columns=list(range(a.shape[1])),flip=False,signed=False,xlabel=bi(xen,xzh),ylabel=bi(yen,yzh))
def compute(topic,production=False):
    def path(lang):return R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011j/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),numbers={},metrics={},plots={},grids={},timelines={},
        scope='Original supplied vectors, annotations, signals and probabilities; no real speaker or speech model.')
    r=d['result'];n=d['numbers'];v=d['metrics'];p=d['plots'];g=d['grids']
    if topic=='speaker-recognition':
        points=r['curve']['points'];eer=r['curve']['eer'];best=points[r['curve']['min_dcf_index']]
        p['tradeoff']=plot([x['false_alarm'] for x in points],[series('miss',[x['miss'] for x in points],'Threshold sweep, tied scores together','阈值扫描，同分一起跨过')],[0,1,0,1],bi('False-accept rate','误接收率'),bi('Miss rate','漏拒率'))
        n.update(eer=eer['rate'],eer_threshold=points[eer['indices'][0]]['threshold'],cost_threshold=best['threshold'],min_dcf=r['curve']['min_dcf'],uniform_mean=r['uniform']['mean'][0],attentive_mean=r['attentive']['mean'][0],gaussian_same=r['gaussian']['same'],gaussian_opposite=r['gaussian']['opposite'])
        v.update(cost_miss=best['miss'],cost_false=best['false_alarm'])
        g['attention']=grid(r['attentive']['weights'],'Channel index','通道索引','Supplied frame index','供给帧索引')
    elif topic=='speaker-diarization':
        d['timelines']['conversation']=dict(start=0,end=6,unit=bi('Time / seconds','时间 / 秒'),rows=[dict(label='R / '+label,segments=[[a,b] for a,b,c in r['reference'] if c==label],color=BLUE) for label in ['A','B']]+[dict(label='H / '+label,segments=[[a,b] for a,b,c in r['hypothesis'] if c==label],color=TEAL) for label in ['x','y']])
        n.update(reference=r['strict']['reference'],miss=r['strict']['miss'],false_alarm=r['strict']['false_alarm'],confusion=r['strict']['confusion'])
        v.update(strict=r['strict']['der'],collar=r['collar']['der'],without_overlap=r['without_overlap']['der'])
        g['mapping']=grid(r['strict']['cooccurrence'],'Reference: 0 A, 1 B','参考：0 A，1 B','Hypothesis: 0 x, 1 y','预测：0 x，1 y')
    else:
        p['probability']=plot(range(len(r['probabilities'])),[series('p',r['probabilities'],'Supplied score','供给分数'),series('on',[.6]*len(r['probabilities']),'Onset = 0.6','开启 = 0.6',TEAL),series('off',[.4]*len(r['probabilities']),'Offset = 0.4','关闭 = 0.4',ORANGE)],[0,11,0,1],bi('Frame index','帧索引'),bi('Speech score','语音分数'))
        p['energy']=plot(range(5),[series('db',r['features']['db'],'Mean-square level','均方能量级'),series('threshold',[-30]*5,'Threshold = -30 dB','阈值 = -30 dB',ORANGE)],[0,4,-120,0],bi('Synthetic frame index','合成帧索引'),bi('Level / dB','能量级 / dB'))
        d['timelines']['intervals']=dict(start=0,end=12,unit=bi('Frame boundary index','帧边界索引'),rows=[dict(label='Kept',segments=r['segmentation']['spans'],color=BLUE),dict(label='Padded',segments=r['padded'],color=TEAL)])
        event=r['segmentation']['events'][0];n.update(end_frame=event['end'],decision_frame=event['detected_at'],wait_frames=event['detected_at']-event['end'],last_duration=r['features']['valid_samples'][-1]/r['features']['sample_rate'])
        v.update(miss=r['energy_metrics']['miss_rate'],false_alarm=r['energy_metrics']['false_alarm_rate'])
    return audio.drawing.drawing.clean(d)

class SpeakerFigure(audio.AudioFigure):
    def __init__(self,w,title,zh):
        super().__init__(w,title,zh)
        self.parts[1]=self.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的合成组件计算；没有运行真实语音模型。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Synthetic components from the article program; no real speech model was run.')
    def chart(self,key,record):
        begin=len(self.parts);super().chart(key,record)
        # Preserve values and axes; avoid an unnecessarily long exponent label.
        for value in record['domain'][2:]:
            if float(value).is_integer() and abs(value)<10000:
                old=f'>{value:.2g}</text>';new=f'>{value:g}</text>'
                self.parts[begin:]=[part.replace(old,new) for part in self.parts[begin:]]
    def timeline(self,key,record):
        x0=68.;ww=self.w-88.;y0=self.y;row_height=38.;duration=record['end']-record['start']
        for i,row in enumerate(record['rows']):
            y=y0+i*row_height;label=row['label']
            if self.zh:label={'Kept':'保留','Padded':'补边'}.get(label,label)
            self.text(20,y+16,label,'small')
            self.line(x0,y+20,x0+ww,y+20)
            for j,(a,b) in enumerate(row['segments']):
                if not record['start']<=a<b<=record['end']:raise ValueError('Timeline interval outside axes')
                x=x0+(a-record['start'])/duration*ww;width=(b-a)/duration*ww
                self.parts.append(f'<rect x="{x:.8f}" y="{y}" width="{width:.8f}" height="20" fill="{row["color"]}" fill-opacity="0.8" data-timeline="{key}" data-row="{i}" data-segment="{j}" data-start="{a}" data-end="{b}" data-left="{x0}" data-width="{ww}" data-top="{y0}" data-row-height="{row_height}"/>')
        bottom=y0+len(record['rows'])*row_height
        for value in [record['start'],(record['start']+record['end'])/2,record['end']]:
            x=x0+(value-record['start'])/duration*ww;self.text(x,bottom,f'{value:g}','small','middle')
        self.y=bottom+28;self.para(record['unit']['zh' if self.zh else 'en'])

def render(topic,d,zh,mobile):
    titles={'speaker-recognition':('Scores need a threshold','分数需要阈值'),'speaker-diarization':('One timeline, three scores','一条时间线，三种分数'),'voice-activity-detection':('From scores to intervals','从分数到区间')}
    c=SpeakerFigure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;v=d['metrics']
    def n(key,en,cn):c.number(d,key,en,cn)
    if topic=='speaker-recognition':
        c.para(t('Four target and four non-target trials. Scores are supplied, not produced by a voice encoder.','4个同人、4个异人试验。分数直接给定，不来自人声编码器。'))
        c.chart('tradeoff',d['plots']['tradeoff']);c.para(t('Linear error-rate axes, not a normal-deviate DET plot.','线性错误率坐标，不是正态分位数DET图。'))
        n('eer','Equal-error rate','等错误率');n('eer_threshold','Equal-error threshold','等错误阈值');n('cost_threshold','Minimum-cost threshold','最小成本阈值');n('min_dcf','Minimum normalized cost','最小归一化成本')
        c.para(t('Prior 0.01; miss cost 10, false-accept cost 1. At threshold 0.9:','先验0.01，漏拒成本10、误接收成本1。阈值0.9时：'))
        c.metric(t('Miss rate','漏拒率'),v['cost_miss'],1,'cost_miss',ORANGE);c.metric(t('False-accept rate','误接收率'),v['cost_false'],1,'cost_false',TEAL)
        c.heading('Different time weights per channel','每个通道的时间权重不同');c.grid('attention',d['grids']['attention'])
        c.para(t('Each column sums to 1. Frame values remain fixed.','每列权重和为1，帧值保持不变。'));n('uniform_mean','Channel 0 / uniform mean','通道0 / 均匀均值');n('attentive_mean','Channel 0 / attentive mean','通道0 / 注意力均值')
        c.heading('An invented Gaussian comparison','虚构Gaussian比较');n('gaussian_same','Pair (1,1) / log ratio','向量对(1,1) / log比');n('gaussian_opposite','Pair (1,-1) / log ratio','向量对(1,-1) / log比')
        c.para(t('Between-identity and within-recording variances are both 1. No real-voice calibration or authentication claim.','身份间与录音内方差都为1；没有真实人声校准或认证结论。'))
    elif topic=='speaker-diarization':
        c.para(t('R is reference; H is hypothesis. Both axes and bars use actual seconds.','R为参考，H为预测；坐标和条长都使用真实秒数。'));c.timeline('conversation',d['timelines']['conversation'])
        c.para(t('A: [0,3), B: [2,5); x: [0.2,3), y: [3,5.2). Evaluation: [0,6).','A:[0,3)，B:[2,5)；x:[0.2,3)，y:[3,5.2)。评价区域[0,6)。'))
        c.heading('Global label matching','全局标签匹配');c.grid('mapping',d['grids']['mapping']);c.para(t('Cells are shared activity in seconds. Best mapping: x to A, y to B.','单元是共同活动秒数；最佳映射x→A、y→B。'))
        n('reference','Reference speaker-seconds','参考说话人秒数');n('miss','Missed speaker-seconds','漏检说话人秒数');n('false_alarm','False-alarm speaker-seconds','误报说话人秒数');n('confusion','Confused speaker-seconds','混淆说话人秒数')
        c.heading('Same prediction, changed protocol','预测相同，协议不同')
        for key,en,cn,color in [('strict','No collar, keep overlap','无collar、计重叠',BLUE),('collar','Collar full width 0.4 s','collar全宽0.4秒',TEAL),('without_overlap','No collar, exclude overlap','无collar、不计重叠',ORANGE)]:c.metric(t(en,cn),v[key],.25,key,color)
        c.para(t('DER scale 0–0.25. Denominators: 6, 4.4 and 4 speaker-seconds. These are not three competing models.','DER标尺0—0.25，分母分别6、4.4、4个人秒；不是三个互相比较的模型。'))
        c.para(t('Supplied embeddings with average cosine linkage: labels [0,0,1,1,2]. This is not waveform separation.','供给嵌入用平均余弦联结得到[0,0,1,1,2]；这不是音轨分离。'))
    else:
        c.para(t('Each point is one supplied frame score. Lines connect points for reading; they do not define scores between frames.','每个点是一帧供给分数；连线便于阅读，不定义帧间的分数。'));c.chart('probability',d['plots']['probability'])
        c.para(t('Need 2 low frames to close, and 2 speech frames to keep. The intermediate 0.5 cancels a pending low run.','连续2个低帧才关闭，语音至少2帧才保留；中间值0.5取消待确认低帧。'))
        c.timeline('intervals',d['timelines']['intervals']);n('end_frame','Reported end / frame','报告终点 / 帧');n('decision_frame','Decision after reading / frames','作决定时已读 / 帧');n('wait_frames','Waiting delay / frames','等待延迟 / 帧')
        c.para(t('At an illustrative 20 ms hop: end 120 ms, decision 160 ms. This is not Silero\'s 32 ms model-window setting.','以示例20ms步长计：终点120ms、决定160ms；不是Silero的32ms模型窗口配置。'))
        c.heading('Energy can keep the wrong sound','能量也会留下错误声音');c.chart('energy',d['plots']['energy']);n('last_duration','Last partial frame / seconds','末尾短帧 / 秒')
        c.metric(t('Miss rate / synthetic labels','漏检率 / 合成标签'),v['miss'],1,'miss',ORANGE);c.metric(t('False-alarm rate / synthetic labels','误报率 / 合成标签'),v['false_alarm'],1,'false_alarm',TEAL)
        c.para(t('Labels intentionally mark the quiet tone as speech and the loud square-like signal as non-speech. This is a counterexample, not detector accuracy.','标签有意把轻正弦标语音、响近似方波标非语音；这是反例，不是检测器真实精度。'))
    c.para(t('Computed teaching data. Assumptions, complete code and exercises are in the article.','教学数据实际计算；假设、完整代码与练习见正文。'))
    return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        d=compute(topic,args.production);folder=R/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);p=folder/'data.json'
        if p.exists():
            if not audio.drawing.drawing.equivalent(d,json.loads(p.read_text())):raise ValueError('Preserve changed numerical evidence')
        else:
            with p.open('x') as out:json.dump(d,out,indent=2,ensure_ascii=False,allow_nan=False);out.write('\n')
        for lang in ['en','zh']:
            for mobile in [False,True]:(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
        print(topic+': four computed SVGs')
if __name__=='__main__':main()
