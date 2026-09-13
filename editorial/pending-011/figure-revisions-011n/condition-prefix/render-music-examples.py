"""Draw original music teaching figures from actual bilingual MDX programs.

Numeric snapshots are immutable. SVG redraws require fresh visual validation.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('shared_audio',R/'scripts/render-codecs-metrics-examples.py');shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)
audio=shared.audio;BLUE,TEAL,ORANGE=shared.BLUE,shared.TEAL,shared.ORANGE
bi,plot,series,bars=shared.bi,shared.plot,shared.series,shared.bars
TOPICS=('music-information-retrieval','music-generation')
def grid(values,enx,zhx,eny,zhy,signed=False):
    a=np.asarray(values)
    return dict(values=a.tolist(),rows=list(range(a.shape[0])),columns=list(range(a.shape[1])),flip=False,signed=signed,xlabel=bi(enx,zhx),ylabel=bi(eny,zhy))
def compute(topic,production=False):
    if topic not in TOPICS:raise ValueError('Unknown topic')
    def path(l):return R/(f'src/content/articles/{l}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011n/{topic}/{l}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(l).read_text(),re.S) for l in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact bilingual program required')
    source=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(source,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(source.encode()).hexdigest(),result=m.demo(),numbers={},plots={},grids={},bars={},scope='Original synthetic retrieval and fixed-grid symbolic music computations; no corpus benchmark, audio model or listening score.')
    r=d['result'];n=d['numbers'];p=d['plots'];g=d['grids'];b=d['bars']
    if topic==TOPICS[0]:
        g['chroma']=grid(r['query_chroma'],'Pitch class / C=0, C#=1, ..., B=11','音高类 / C=0、C#=1、…、B=11','Query frame / 0 to 3; L2-normalized power','查询帧 / 0至3；L2归一化功率')
        path=np.asarray(r['aligned']['path']);p['path']=plot(path[:,1],[series('actual',path[:,0],'Returned path','实际路径')],[0,10,0,3],bi('Document frame / zero based','文档帧 / 从0编号'),bi('Query frame / zero based','查询帧 / 从0编号'))
        b['cost']=bars([bi('Transposed + stretched','移调且拉伸'),bi('Wrong intervals','音程不同'),bi('Changed order','顺序不同'),bi('No shift search','不搜索移调')],[r['scores'][k] for k in ('transposed_stretched','wrong_intervals','changed_order')]+[r['without_transposition']],[0,1],bi('DTW sum / four query frames','DTW总成本 / 4个查询帧'),[BLUE,ORANGE,ORANGE,TEAL])
        p['tempo']=plot(r['tempo']['lags'],[series('normalized',r['tempo']['overlap_normalized'],'Overlap-normalized','按重叠数归一化')],[1,32,0,.15],bi('Lag / samples at 16 Hz','滞后 / 16Hz下的样本数'),bi('Pulse autocorrelation / unitless','脉冲自相关 / 无量纲'))
        ap=m.average_precision(['a','b','c','d'],{'a','c'})
        p['precision']=plot(range(1,5),[series('precision',ap['precision'],'Precision at each rank','各排名位置的precision')],[1,4,0,1],bi('Rank / relevant items at 1 and 3','排名 / 第1、3项相关'),bi('Precision / unitless','精确率 / 无量纲'))
        n.update(shift=r['aligned']['shift'],start=r['aligned']['start'],end=r['aligned']['end'],octave_distance=r['octave_chroma_distance'],bpm8=r['tempo']['bpm'][7],bpm16=r['tempo']['bpm'][15],ap=ap['ap'])
    else:
        g['attention']=grid(np.array(r['attention'])[:8,:8],'Key position / shifted input, first 8','键位置 / 移位输入的前8项','Query position / first 8; rows sum to one','查询位置 / 前8项；各行和为1')
        p['loss']=plot(range(0,301,10),[series('nll',r['training']['history'],'Mean training NLL','平均训练NLL')],[0,300,0,2.3],bi('Training update / every tenth step','训练步数 / 每10步取点'),bi('NLL / natural log per token','NLL / 每token自然对数'))
        p['condition']=plot(range(9),[series('mode0',r['condition_probabilities']['0'],'Condition 0','条件0'),series('mode1',r['condition_probabilities']['1'],'Condition 1','条件1',TEAL)],[0,8,0,.4],bi('Output ID / 0 to 7 pitches; 8 REST','输出编号 / 0至7音高；8休止'),bi('Next-token probability / same prefix','下一token概率 / 相同前缀'))
        g['delay']=grid(r['delay_layout'],'Codebook / 0 to 2','码本 / 0至2','Emission step / 0 to 5','发射步骤 / 0至5',True)
        g['joint']=grid(r['parallel_counterexample']['true_joint'],'Second bit / 0 or 1','第二比特 / 0或1','First bit / exact joint probability','第一比特 / 真实联合概率')
        g['independent']=grid(r['parallel_counterexample']['independent_joint'],'Second bit / 0 or 1','第二比特 / 0或1','First bit / product of marginals','第一比特 / 边缘概率乘积')
        n.update(parameters=r['parameter_count'],first=r['training']['first'],last=r['training']['last'],causal_error=r['causal_prefix_error'],delay_steps=len(r['delay_layout']),impossible=r['parallel_counterexample']['impossible_mass'])
    return audio.drawing.drawing.clean(d)

def render(topic,d,zh,mobile):
    titles={TOPICS[0]:('Find the shifted tune','找回移调的旋律'),TOPICS[1]:('Predict the next note','预测下一个音符')}
    c=audio.AudioFigure(360 if mobile else 640,titles[topic][zh],zh)
    def para(en,cn):c.para(c.choose(en,cn))
    def chart(k):c.chart(k,d['plots'][k])
    def matrix(k):c.grid(k,d['grids'][k])
    def number(k,en,cn):c.number(d,k,en,cn)
    if topic==TOPICS[0]:
        para('Four synthetic notes: MIDI 60, 64, 67, 60. Each audio frame has 1024 samples at 4096 Hz.','四个合成音：MIDI 60、64、67、60。每音频帧1024点、采样率4096Hz。')
        c.heading('Pitch classes','音高类');matrix('chroma')
        para('Darker blue means greater normalized power. Octaves share a class; finite FFT leakage leaves small differences.','深蓝表示归一化功率较大。不同八度归入同类，有限FFT泄漏仍留下小差异。');number('octave_distance','Octave feature distance','八度特征距离')
        c.heading('What DTW returns','DTW实际返回什么');chart('path');number('shift','Circular shift / classes','循环移调 / 音高类');number('start','Start frame','起始帧');number('end','End frame','结束帧')
        para('Shift 10 equals -2 modulo 12. The path returns frames 3 to 8, not the full repeated segment 2 to 9. Free alignment can compress duration.','移调10模12等于−2。实际路径返回3至8帧，没有完整覆盖重复片段2至9；自由对齐可以压缩时长。')
        shared.draw_bars(c,'cost',d['bars']['cost'])
        para('The tiny first bar is real: about 7.37e-8, not zero. These three candidates are invented; no corpus accuracy claim.','第一条很短：约7.37e−8，并非0。三个候选均为合成例子，不能据此报告语料准确率。')
        c.heading('Two tempo readings','两种速度读法');chart('tempo');number('bpm8','Lag 8 / BPM','滞后8 / BPM');number('bpm16','Lag 16 / BPM','滞后16 / BPM')
        para('Separate 16 Hz pulse sequence: one pulse every eight samples. Both peaks equal 0.125 after overlap normalization. This is not the 4 Hz audio feature sequence above.','独立16Hz脉冲序列，每8点一个脉冲；按重叠数归一化后两峰均.125。它不是上面的4Hz音频特征序列。')
        c.heading('Score relevant hits','只在相关项计分');chart('precision');number('ap','AP / relevant ranks 1 and 3','AP / 相关项在第1、3位')
        para('AP = (1 + 2/3) / 2 = 5/6. Precision at ranks 2 and 4 is plotted but excluded from this average. No relevant items: undefined, not zero.','AP=(1+2/3)/2=5/6。第2、4位precision画在图上，但不进入这个平均。没有相关项时无定义，不补为0。')
    else:
        para('A 143-parameter model trained on two invented patterns. Fixed 0.25-second token grid; eight pitches plus REST.','143参数模型，训练数据为两个虚构模式。每token固定.25秒，8个音高加休止。')
        c.heading('Causal attention','因果注意力');matrix('attention');number('causal_error','Changed future / prefix error','改变未来 / 前缀误差')
        para('White cells above the diagonal are masked to zero. Input i contains the previous token; relative distances count token positions, not seconds.','对角线上方的白格被掩为0。输入i装前一个token；相对距离按token位置算，不按秒算。')
        chart('loss');number('first','Initial NLL','初始NLL');number('last','Final NLL','最终NLL');number('parameters','Trainable parameters','可训练参数')
        para('All 143 gradients checked. The loss is on the training patterns, with no held-out songs or listening evaluation.','全部143个梯度已核对。损失只来自训练模式，没有留出歌曲或听感评测。')
        c.heading('Change the condition','改变条件');chart('condition')
        para('Same prefix [0,3,4]; output IDs 0..7 map to MIDI [60,62,63,64,67,69,70,72]. Lines join discrete categories only to aid comparison.','相同前缀[0,3,4]；输出0至7对应MIDI [60,62,63,64,67,69,70,72]。连线只方便比较离散类别。')
        for mode in ('0','1'):
            values=d['result']['samples'][mode][:8]
            para(f'Sampled first 8 / condition {mode}: {values}',f'采样前8项 / 条件{mode}：{values}')
        para('Sampling uses prefix [0], seed 3 and 24 tokens = 6 seconds. Each non-REST token is a separate note; no audio or MIDI file is synthesized.','采样前缀[0]、种子3，24token=6秒；每个非休止token单独成音符，没有合成音频或MIDI文件。')
        c.heading('Delay the codebooks','延迟不同码本');matrix('delay');number('delay_steps','Steps including the tail','含尾部的步骤数')
        para('Four frames, three codebooks: 4+3-1=6 steps. -1 (orange) is absent, not a token. Blue/white values are IDs 0..7, not probabilities. No BOS row in this separate example.','4帧、3码本：4+3−1=6步。−1（橙色）是缺项，不是token；蓝/白值是0至7编号，不是概率。这个独立例子没有BOS行。')
        for i,row in enumerate(d['result']['delay_layout']):para(f'Step {i}: {row}',f'第{i}步：{row}')
        c.heading('Independence loses a rule','独立假设丢失约束');matrix('joint');matrix('independent');number('impossible','Mass on impossible pairs','不可能组合的概率质量')
        para('Only equal bits occur in the true joint. Multiplying the marginals puts probability 0.25 on each unequal pair, total 0.5. Parallel prediction needs an explicit modeling assumption.','真实联合分布只有相同比特。边缘相乘给两种不同比特组合各.25，总计.5；并行预测需要明确建模假设。')
    para('Computed from the full article program. Assumptions, derivations and exercises are in the text.','由完整正文程序实际计算；假设、推导和习题见文章。')
    return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        current=compute(topic,args.production);folder=R/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            d=json.loads(path.read_text())
            if not audio.drawing.drawing.equivalent(current,d):raise ValueError('Preserve previous numeric snapshot')
        else:
            d=current
            with path.open('x') as out:json.dump(d,out,ensure_ascii=False,indent=2,allow_nan=False);out.write('\n')
        for l in ('en','zh'):
            for mobile in (False,True):(folder/(l+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,l=='zh',mobile))
        print(topic+': four computed SVG variants')
if __name__=='__main__':main()
