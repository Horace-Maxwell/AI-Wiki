"""Compute 011i figures from exact bilingual programs, never from model inference.

Numeric JSON is immutable. SVG redraws require fresh geometry/browser evidence.
Production mode requires actual production articles without draft fallback.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,types
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('audio_drawing',ROOT/'scripts/render-audio-foundations-examples.py')
audio=importlib.util.module_from_spec(spec);spec.loader.exec_module(audio)
BLUE,TEAL,ORANGE=audio.BLUE,audio.TEAL,audio.ORANGE
bi,series,plot=audio.bi,audio.series,audio.plot
TOPICS=('wav2vec','hubert')

def grid(a,xen,xzh,yen,yzh):
    a=np.asarray(a)
    return dict(values=a.tolist(),rows=list(range(a.shape[0])),columns=list(range(a.shape[1])),
                flip=False,signed=False,xlabel=bi(xen,xzh),ylabel=bi(yen,yzh))

def compute(topic,production=False):
    def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011i/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('Exact bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),metrics={},numbers={},plots={},grids={},
           scope='Original bounded synthetic component calculations; no full speech model, training corpus or recognition result.')
    r=d['result'];v=d['metrics'];n=d['numbers'];p=d['plots'];g=d['grids']
    g['mask']=grid([np.asarray(r['mask'],int)],'Frame index','帧索引','Mask: 1 hidden, 0 visible','遮盖：1隐藏，0可见')
    n['masked']=int(sum(r['mask']))
    if topic=='wav2vec':
        for condition in ['uniform','collapsed']:
            for kind in ['probability','code']:v[condition+':'+kind]=r[condition+'_diversity'][kind+'_perplexity']
        p['loss']=plot(range(7),[series('loss',r['training_losses'],'Fixed targets, update contexts','固定目标，只更新context')],[0,6,0,2.2],bi('Context update','context更新次数'),bi('Contrastive loss','对比损失'))
        n.update(combinations=3**2,frames=r['geometry']['frames'],stride=r['geometry']['stride_samples'],field=r['geometry']['receptive_field_samples'],duplicate_loss=r['duplicate_example']['loss'])
    else:
        labels=np.asarray(r['teacher']['labels']);g['teacher']=grid(np.eye(3)[labels].T,'Frame index','帧索引','Teacher class / one-hot assignment','教师类别 / one-hot分配')
        p['loss']=plot(range(13),[series('loss',r['training_losses'],'Fixed teacher, update projection','固定教师，只更新投影')],[0,12,0,2],bi('Projection update','投影更新次数'),bi('Masked mean cross-entropy','遮盖位置平均交叉熵'))
        v.update(r['entropy']);n.update(initial_inertia=r['teacher']['inertia'][0],final_inertia=r['teacher']['inertia'][-1],unchanged=int(np.sum(labels==np.asarray(r['next_teacher']['labels']))))
    return audio.drawing.drawing.clean(d)

class SSLFigure(audio.AudioFigure):
    def __init__(self,w,title,zh):
        super().__init__(w,title,zh)
        self.parts[1]=self.parts[1].replace('正文程序的合成音频计算，坐标和单位明确；未进行真实录音或听觉实验。','正文程序的合成组件计算；不是完整语音预训练。').replace('Synthetic audio computations from the article program, with explicit axes and units; no recording or listening study.','Synthetic component calculations from the article; not full speech pretraining.')

def render(topic,d,zh,mobile):
    titles={'wav2vec':('Soft probabilities, hard choices','软概率与硬选择'),'hubert':('What a cluster label teaches','簇标签究竟教什么')}
    c=SSLFigure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;v=d['metrics']
    def n(key,en,cn):c.number(d,key,en,cn)
    if topic=='wav2vec':
        c.para(t('Two codebook groups, three entries each. The bars show sums of group perplexities.','2组码本，每组3项。条形表示各组perplexity之和。'))
        c.heading('Probabilities and argmax differ','概率与argmax不同')
        for condition,en,cn in [('uniform','Uniform logits','均匀logits'),('collapsed','Collapsed logits','集中logits')]:
            c.para(t(en,cn))
            for kind,ken,kcn,color in [('probability','Soft probabilities','软概率',BLUE),('code','Noiseless argmax','无噪声argmax',ORANGE)]:
                key=condition+':'+kind;c.metric(t(ken,kcn),v[key],6,key,color)
        c.para(t('Shared scale 0–6. Ties choose entry 0. Noisy Gumbel training choices are a third distribution.','共用0—6标尺；平分选第0项。带Gumbel噪声的训练选择是第三种分布。'))
        n('combinations','Possible index combinations','可能的索引组合数')
        c.heading('Inspect the contrastive term','检查对比目标');c.chart('loss',d['plots']['loss'])
        c.para(t('Four supplied context/target vectors; six steps of size 0.2. No acoustic encoder or quantizer training.','4个供给context/target向量，步长0.2、更新6次；没有训练声学编码器或量化器。'))
        n('duplicate_loss','All negative vectors equal positive: loss','负例向量全等于正例时的损失')
        c.para(t('Equal negatives are filtered. Zero loss here does not show useful features.','相等负例被过滤；此处零损失不证明特征有用。'))
        c.heading('Count time separately','时间几何另算');c.grid('mask',d['grids']['mask']);n('masked','Hidden frames','隐藏帧数')
        c.para(t('Length 12, spans [2,6) and [4,8): six hidden frames, not eight.','长度12，跨度[2,6)与[4,8)，共遮6帧，不是8帧。'))
        n('stride','Convolution stride / samples','卷积总步长 / 样本');n('field','Receptive field / samples','感受野 / 样本');n('frames','Valid frames from 16000 samples','16000样本的有效帧数')
        c.para(t('At 16 kHz: 20 ms spacing, 25 ms field. Finite valid output length does not change nominal spacing.','16kHz下间隔20ms、感受野25ms；有限有效帧数不改变名义步长。'))
    else:
        c.para(t('Twelve synthetic 2D points; three offline clusters. Cluster numbers are names, not phoneme labels.','12个合成二维点、3个离线簇。簇编号是名字，不是音素标注。'))
        c.grid('teacher',d['grids']['teacher']);c.para(t('One filled cell per column; class IDs have no numerical ordering.','每列一个填色单元；类别编号不表示数值顺序。'))
        n('initial_inertia','Initial squared-distance sum','初始平方距离和');n('final_inertia','Final squared-distance sum','最终平方距离和')
        c.grid('mask',d['grids']['mask']);n('masked','Hidden frames','隐藏帧数')
        c.para(t('Hidden rows use only visible neighbors within radius 2. The toy student has no Transformer.','隐藏行只用半径2内的可见邻居；教学学生没有Transformer。'))
        c.chart('loss',d['plots']['loss']);n('unchanged','Labels unchanged after re-clustering','重聚类后不变的标签数')
        c.para(t('Twelve projection updates of size 0.03; class embeddings fixed. Lower prediction loss did not change the partition.','投影按步长0.03更新12次，类别嵌入固定；预测损失下降没有改变划分。'))
        c.heading('Consistency has a precise limit','一致性的具体边界')
        for key,en,cn,color in [('stable','Stable labels','稳定标签',BLUE),('global_relabel','Global rename','全局改名',TEAL),('inconsistent','Balanced contradictions','各半的矛盾标签',ORANGE)]:c.metric(t(en,cn),v[key],.7,key,color)
        c.para(t('Conditional entropy in nats, scale 0–0.7. Four copies each of context A and B; contradictory targets alternate 0 and 1 within each key.','条件熵单位nat，标尺0—0.7。上下文A、B各4次，矛盾目标在每种键内交替取0和1。'))
        c.para(t('The log(2) bound applies to predictors seeing only the keys; this finite cosine head need not attain it.','log(2)下界适用于只能看到这些键的预测器，本有限余弦头未必能达到。'))
    c.para(t('Original teaching computation. Full assumptions, program and exercises are in the article.','原创教学计算；完整假设、程序与练习见正文。'))
    return c.finish()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        d=compute(topic,args.production);folder=ROOT/'public/examples/audio'/topic;folder.mkdir(parents=True,exist_ok=True);p=folder/'data.json'
        if p.exists():
            if not audio.drawing.drawing.equivalent(d,json.loads(p.read_text())):raise ValueError('Preserve changed numeric evidence before regeneration')
        else:
            with p.open('x') as out:json.dump(d,out,indent=2,ensure_ascii=False,allow_nan=False);out.write('\n')
        for lang in ['en','zh']:
            for mobile in [False,True]:(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
        print(topic+': four computed SVGs')

if __name__=='__main__':main()
