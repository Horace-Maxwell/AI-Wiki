"""Compute original bilingual SVGs from the exact 010ab MDX programs.

Default reads written drafts; --production reads production only. Numerical
JSON is immutable once created. SVG redraws require renewed visual review.
"""
from pathlib import Path
import argparse,hashlib,html,json,math,re,types
ROOT=Path(__file__).resolve().parents[1]
TOPICS=('word2vec','glove','fasttext')
BLUE='#2563eb';TEAL='#087f8c';ORANGE='#b54735';GRAY='#8494aa'


def equivalent(a,b):
    if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(equivalent(v,b[k]) for k,v in a.items())
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(equivalent(v,w) for v,w in zip(a,b))
    if isinstance(a,float):return isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b


def compute(topic,production=False):
    path=ROOT/(f'src/content/articles/en/{topic}.mdx' if production else f'editorial/pending-010/drafts-010ab/{topic}/en.mdx')
    blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
    if len(blocks)!=1:raise ValueError('Expected one complete MDX program')
    code=blocks[0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__)
    data={'programSHA256':hashlib.sha256(code.encode()).hexdigest(),'result':m.demo(),
          'scope':'Original tiny deterministic examples; objective values are not semantic-quality evaluations. Dense teaching code, not production throughput.'}
    if topic=='word2vec':data['noise_comparison']={str(p):m.noise_distribution([1,16],p).tolist() for p in (1.,.75,.5)}
    if topic=='glove':
        data['aba_counts']=m.cooccurrences([['a','b','a']])['matrix'].tolist()
        data['weight_samples']={'x':[0,.5,1,2,3,5],'f':m.weighting([0,.5,1,2,3,5]).tolist()}
    return data


class Canvas:
    def __init__(self,w,h,title,desc):
        self.w=w;self.h=h
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(desc)}</desc>',
        '<style>text{font-family:Arial,"Noto Sans CJK SC",sans-serif;font-size:14px;fill:#172b4d}.heading{font-size:20px;font-weight:700}.section{font-size:16px;font-weight:700}.small{font-size:12px;fill:#53657d}.mono{font-family:monospace;font-size:13px}</style>',
        f'<rect width="{w}" height="{h}" rx="16" fill="#f5f8fd"/>']
    def text(self,x,y,value,cls='',anchor='start',attrs=''):
        self.parts.append(f'<text x="{x:.3f}" y="{y:.3f}" class="{cls}" text-anchor="{anchor}" {attrs}>{html.escape(str(value))}</text>')
    def rect(self,x,y,w,h,fill,attrs=''):
        self.parts.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.6f}" height="{h:.3f}" rx="3" fill="{fill}" {attrs}/>')
    def line(self,x1,y1,x2,y2):self.parts.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#a9b8cb" fill="none"/>')
    def bar(self,x,y,w,v,maximum,color,key):
        if not 0<=v<=maximum:raise ValueError((key,v,maximum))
        self.rect(x,y,w,10,'#e0e7f1',f'data-track="{key}"')
        self.rect(x,y,w*v/maximum,10,color,f'data-bar="{key}" data-value="{v}" data-maximum="{maximum}"')
    def trace(self,values,x,y,w,h,maximum,key,color):
        if len(values)<2 or not all(0<=v<=maximum for v in values):raise ValueError(key)
        self.line(x,y,x,y+h);self.line(x,y+h,x+w,y+h)
        points=' '.join(f'{x+i*w/(len(values)-1):.6f},{y+h-h*v/maximum:.6f}' for i,v in enumerate(values))
        self.parts.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5" data-trace="{key}" data-x="{x}" data-y="{y}" data-width="{w}" data-height="{h}" data-maximum="{maximum}"/>')
        self.text(x-8,y+5,maximum,'small','end');self.text(x-8,y+h+5,0,'small','end')
        self.text(x,y+h+20,0,'small');self.text(x+w,y+h+20,len(values)-1,'small','end')
    def finish(self):return '\n'.join(self.parts+['</svg>'])+'\n'


def word2vec(d,zh,mobile):
    r=d['result'];w=360 if mobile else 640;c=Canvas(w,1420,'词向量怎样学到一次更新' if zh else 'What does one update learn?',
      '固定窗口事件、三条实际优化轨迹、噪声分布和重复抽样的梯度。' if zh else 'Fixed-window events, three computed loss traces, noise distributions and a duplicate-draw gradient.')
    c.text(20,34,'词向量怎样学到一次更新' if zh else 'What does one update learn?','heading')
    c.text(20,62,'blue bird flies；窗口半径为1。' if zh else 'blue bird flies; window radius 1.','small')
    c.text(20,100,'Skip-gram','section');c.text(20,129,'bird → blue ; bird → flies','mono')
    c.text(20,165,'CBOW','section');c.text(20,194,'mean(blue, flies) → bird','mono')
    c.text(20,229,f'{len(r["training"])}句 / {len(r["vocabulary"])}词型 / 21词次' if zh else f'{len(r["training"])} sentences / {len(r["vocabulary"])} types / 21 tokens','small')
    c.text(20,254,f'Skip-gram {len(r["skipgram_events"])} / CBOW {len(r["cbow_events"])} '+('个事件' if zh else 'events'),'small')
    c.line(20,276,w-20,276)
    c.text(20,307,'跟踪损失，不给语义打分' if zh else 'Trace loss, not semantic quality','section')
    c.text(20,333,'各图0—2.5；横轴为接受的更新次数。' if zh else 'Each y: 0–2.5; x: accepted updates.','small')
    for i,(key,label,color) in enumerate([('skipgram_softmax','Skip-gram / softmax',BLUE),('cbow_softmax','CBOW / softmax',TEAL),('sgns_fixed_draws','SGNS / K=2',ORANGE)]):
        y=368+i*179;v=r['runs'][key]['loss_trace'];c.text(20,y,label,'mono')
        c.text(w-20,y+23,f'{v[0]:.6f} → {v[-1]:.6f}','mono','end',f'data-endpoints="{key}"')
        c.trace(v,45,y+37,w-73,92,2.5,key,color)
    c.text(20,891,'目标不同，不能按终值选“最好模型”。' if zh else 'Different objectives; no model ranking.','small')
    c.line(20,913,w-20,913);c.text(20,945,'相同词频，不同噪声分布' if zh else 'One count pair, three noise laws','section')
    c.text(20,972,'词频[1,16]；下面是第二个词的概率。' if zh else 'Counts [1,16]; probability of word 2.','small')
    for i,p in enumerate(['1.0','0.75','0.5']):
        y=1005+i*48;v=d['noise_comparison'][p][1];c.text(20,y+10,f'p={p}','mono');c.bar(100,y,w-190,v,1,BLUE,f'noise:{p}');c.text(w-20,y+10,f'{v:.4f}','mono','end')
    c.text(20,1155,'共享0—1标尺；分母也随幂次改变。' if zh else 'Shared 0–1 scale; renormalize each law.','small')
    c.line(20,1178,w-20,1178);c.text(20,1210,'重复噪声会累计梯度' if zh else 'Duplicate draws add gradients','section')
    c.text(20,1241,'h=[1,0]; positive=1; noise=[2,2]','mono')
    c.text(20,1270,'W=0 → sigmoid: [.5, .5, .5]','mono')
    c.text(20,1299,'sum=1.5; grad(row 2)=[1,0]','mono',attrs=f'data-duplicate-gradient="{r["hand"]["sgns_output_gradient"][2][0]}"')
    c.text(20,1331,'三个二分类分数，不是词表概率分布。' if zh else 'Binary scores, not a word distribution.','small')
    c.text(20,1362,'同一噪声出现两次，就贡献两次。' if zh else 'The same negative contributes twice.','small')
    c.text(20,1392,'全批次回溯；未复现作者训练吞吐量。' if zh else 'Batch backtracking; no throughput claim.','small')
    return c.finish()


def glove(d,zh,mobile):
    r=d['result'];w=360 if mobile else 640;c=Canvas(w,1400,'共现次数如何变成几何' if zh else 'From counts to geometry',
      '全部实际共现格、计数权重、损失轨迹和得分不变的参数变换。' if zh else 'All computed cooccurrences, weights, loss and a score-preserving parameter transformation.')
    c.text(20,34,'共现次数如何变成几何' if zh else 'From counts to geometry','heading')
    c.text(20,62,'半径2，对称，按距离倒数计数。' if zh else 'Radius 2; symmetric inverse distance.','small')
    vocab=r['vocabulary']
    for i in range(2):c.text(20,91+24*i,' · '.join(f'{j} {vocab[j]}' for j in range(i*3,i*3+3)),'mono')
    xs=[97+j*(w-125)/5 for j in range(6)]
    for j,x in enumerate(xs):c.text(x,157,j,'mono','middle')
    for i,row in enumerate(r['cooccurrences']):
        y=194+39*i;c.text(20,y,i,'mono')
        for j,(x,v) in enumerate(zip(xs,row)):
            c.rect(x-16,y-23,32,31,'#dce9ff' if v else '#fff')
            c.text(x,y,f'{v:g}','mono','middle',f'data-cell="{i}:{j}"')
    c.text(20,436,'行=中心词，列=上下文；0格不参与拟合。' if zh else 'Rows: words; columns: contexts.','small')
    c.text(20,463,'本例20个正格，16个未观测格。' if zh else '20 positive cells; 16 unobserved cells.','small')
    c.text(20,492,'a b a → [[1,2],[2,0]]','mono',attrs='data-aba="true"')
    c.text(20,520,'两个不同位置的a产生对角线计数。' if zh else 'Different a positions fill a diagonal.','small')
    c.line(20,545,w-20,545);c.text(20,577,'稀少共现的权重更低' if zh else 'Rare counts get less weight','section')
    c.text(20,605,'教学xmax=3，α=.75；论文xmax=100。' if zh else 'Here xmax=3, alpha=.75; paper: 100.','small')
    for i,(x,f) in enumerate(zip(d['weight_samples']['x'],d['weight_samples']['f'])):
        y=637+i*33;c.text(20,y+10,f'x={x:g}','mono');c.bar(99,y,w-186,f,1,TEAL,f'weight:{x:g}');c.text(w-20,y+10,f'{f:.4f}','mono','end')
    c.text(20,853,'共享0—1标尺；0格不以0为回归目标。' if zh else 'Scale 0–1; zero is not a regression target.','small')
    c.line(20,876,w-20,876);c.text(20,908,'正格上的加权半平方和' if zh else 'Half weighted-square sum','section')
    v=r['loss_trace'];c.text(20,937,f'{v[0]:.6f} → {v[-1]:.6f}','mono',attrs='data-endpoints="glove"')
    c.trace(v,45,960,w-73,135,6,'glove',BLUE)
    c.text(20,1145,'横轴为接受更新；不等于语义评测。' if zh else 'x: accepted updates; no semantic test.','small')
    c.line(20,1168,w-20,1168);c.text(20,1200,'交叉得分相同，词间角度可变' if zh else 'Same scores, different angles','section')
    for i,(key,label) in enumerate([('old_word_cosine','变换前' if zh else 'Before'),('new_word_cosine','变换后' if zh else 'After')]):
        y=1234+i*44;v=r['nonidentifiability'][key];c.text(20,y+10,label,'small');c.bar(100,y,w-200,v,1,BLUE if i==0 else TEAL,f'cos:{key}');c.text(w-20,y+10,f'{v:.6f}','mono','end')
    c.text(20,1340,'本例余弦标尺0—1；交叉得分矩阵不变。' if zh else 'Here cosine 0–1; cross-scores unchanged.','small')
    c.text(20,1370,'变换见正文；不说明词义也保持不变。' if zh else 'See the parameter transform in the text.','small')
    return c.finish()


def fasttext(d,zh,mobile):
    r=d['result'];w=360 if mobile else 640;c=Canvas(w,1530,'一个新词的向量从哪来' if zh else 'A vector for an unseen word',
      '字符子串与整词行、OOV更新覆盖、碰撞反例以及实际SGNS轨迹。' if zh else 'Character substrings, whole-word rows, OOV update coverage, a collision and the actual SGNS trace.')
    c.text(20,34,'一个新词的向量从哪来' if zh else 'A vector for an unseen word','heading')
    c.text(20,62,'cats：字符长度3—4，61个哈希桶。' if zh else 'cats: character lengths 3–4; 61 buckets.','small')
    c.text(20,99,'特征（保留出现次数）' if zh else 'Feature occurrence','section');c.text(w-20,99,'参数行' if zh else 'Row','small','end')
    for i,t in enumerate(r['known_mean']['trace']):
        y=133+i*31;label=('整词 ' if zh else 'word ') if t['kind']=='whole_word' else ''
        c.text(20,y,label+t['text'],'mono');c.text(w-20,y,t['id'],'mono','end',f'data-feature="{i}" data-token="{html.escape(t["text"],quote=True)}"')
    c.text(20,398,'整词cats与子串cats使用不同参数行。' if zh else 'Whole cats and substring cats use','small')
    c.text(20,423,'8次贡献：sum = 8 × mean。' if zh else 'different rows; sum = 8 × mean.','small')
    c.line(20,447,w-20,447);c.text(20,479,'能算出，不等于学过这个词' if zh else 'Computable does not mean learned','section')
    c.text(20,507,'逐次计数，不是去重后的参数行数。' if zh else 'Occurrences, not distinct parameter rows.','small')
    for i,q in enumerate(r['queries']):
        y=542+i*105;seen=sum(t['seen_gram'] is True for t in q['trace'])
        c.text(20,y,q['word']+(' / 已知词' if zh and q['known_word'] else ' / OOV' if not q['known_word'] else ' / known'),'mono')
        c.text(20,y+28,('全部 / 已更新行贡献 / 见过子串' if zh else 'All / touched row / seen raw substring'),'small')
        c.text(20,y+55,f'{q["feature_count"]} / {q["used_in_update_occurrences"]} / {seen}','mono',attrs=f'data-coverage="{q["word"]}"')
    c.text(20,860,'后两项会重叠，不能相加当作总数。' if zh else 'Last two overlap; do not add them.','small')
    c.text(20,888,'東京无已见子串，也可能借到更新过的桶。' if zh else 'Unseen substrings can hit touched buckets.','small')
    c.line(20,911,w-20,911);c.text(20,943,'把所有子串挤进一个桶' if zh else 'Put every substring in one bucket','section')
    c.text(20,974,'zzzz / qqqq → '+('向量完全相同' if zh else 'equal vectors'),'mono',attrs=f'data-collision="{str(r["collision"]["equal_vectors"]).lower()}"')
    c.text(20,1004,'没有共同原始子串；这里也没有更新。' if zh else 'No shared raw grams; no updates here.','small')
    c.text(20,1032,'这个碰撞说明不了两个词的语义。' if zh else 'This collision says nothing about meaning.','small')
    c.line(20,1055,w-20,1055);c.text(20,1087,'固定负样本的实际损失' if zh else 'Loss with fixed negative draws','section')
    c.text(20,1116,'sum训练，K=2；导出另用mean。' if zh else 'Sum training, K=2; mean export.','small')
    v=r['loss_trace'];c.text(20,1145,f'{v[0]:.6f} → {v[-1]:.6f}','mono',attrs='data-endpoints="fasttext"');c.trace(v,45,1167,w-73,130,2.5,'fasttext',BLUE)
    c.text(20,1346,'横轴为接受更新；训练集只有12个事件。' if zh else 'x: accepted updates; only 12 events.','small')
    c.line(20,1369,w-20,1369);c.text(20,1400,'字节有符号规则会影响哈希' if zh else 'Signed bytes change a hash','section')
    c.text(20,1429,'é: '+str(r['hash_examples']['é']['legacy_signed'])+' / '+str(r['hash_examples']['é']['unsigned_fnv1a']),'mono',attrs='data-hash="é"')
    c.text(20,1458,'依次为作者兼容值 / 无符号FNV-1a。' if zh else 'Author-compatible / unsigned FNV-1a.','small')
    c.text(20,1494,'字符子串不是监督分类的词n-gram。' if zh else 'Character grams differ from word n-grams.','small')
    return c.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        data=compute(topic,args.production);folder=ROOT/'public/examples/nlp'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            if not equivalent(data,json.loads(path.read_text())):raise ValueError(f'Preserve changed numerical data: {path}')
        else:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        for locale in ('en','zh'):
            for mobile in (False,True):(folder/(locale+('-mobile' if mobile else '')+'.svg')).write_text(globals()[topic](data,locale=='zh',mobile))
        print(f'{topic}: four original SVGs from {data["programSHA256"][:12]}')
if __name__=='__main__':main()
