"""Original numeric figures for 010ac; execute exact MDX, never an old fallback.

Numerical JSON is immutable after creation; a changed computation requires a new
reviewed version. SVG redraws require renewed geometry and browser validation.
"""
from pathlib import Path
import argparse,hashlib,html,json,math,re,types
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
TOPICS=('part-of-speech','named-entity-recognition','constituency-parsing','dependency-parsing','contextual-embeddings')
BLUE='#2563eb';TEAL='#087f8c';ORANGE='#b54735';GRAY='#8494aa'


def clean(value):
    if isinstance(value,np.ndarray):return clean(value.tolist())
    if isinstance(value,dict):return {k:clean(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [clean(v) for v in value]
    if isinstance(value,np.generic):return value.item()
    return value


def equivalent(a,b):
    if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(equivalent(v,b[k]) for k,v in a.items())
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(equivalent(x,y) for x,y in zip(a,b))
    if isinstance(a,float):return isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b


def compute(topic,production=False):
    path=ROOT/(f'src/content/articles/en/{topic}.mdx' if production else f'editorial/pending-010/drafts-010ac/{topic}/en.mdx')
    blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
    if len(blocks)!=1:raise ValueError('Expected one complete current MDX program')
    code=blocks[0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__)
    d={'programSHA256':hashlib.sha256(code.encode()).hexdigest(),'result':m.demo(),'metrics':{},
       'scope':'Original computed teaching examples. No corpus benchmark or semantic-quality claim.'};r=d['result'];v=d['metrics']
    if topic=='part-of-speech':
        hand={'tags':['N','V'],'vocabulary':['<UNK>','x','y'],'transition':np.array([[.2,.6,.2],[.6,.1,.3],[.4,.4,.2]]),'emission':np.array([[.1,.6,.3],[.2,.2,.6]])}
        d['hand']=m.decode(hand,['x','y'])
        for i,row in enumerate(d['hand']['posteriors']):
            for j,value in enumerate(row):v[f'post:{i}:{j}']=value
        v.update(joint=math.exp(d['hand']['log_joint']),evidence=math.exp(d['hand']['log_evidence']),hmm=r['hmm_accuracy']['token_accuracy'],baseline=r['majority_accuracy']['token_accuracy'])
    elif topic=='named-entity-recognition':
        for k,policy in [('valid','True'),('all','False')]:v[k]=math.exp(r['zero_score_models'][policy]['loss'])
        for k,field in [('short','span_boundary_error'),('long','outside_inflation')]:
            v[k+':accuracy']=r[field]['token_accuracy'];v[k+':f1']=r[field]['f1']
        d['goldSpans']=m.spans(r['gold'][0]);d['shortSpans']=m.spans(['B-PER','O','B-ORG','O'])
    elif topic=='constituency-parsing':
        alt=('S',('NP','I'),('VP',('V','saw'),('NP',('NP',('DET','the'),('N','man')),('PP',('P','with'),('NP',('DET','a'),('N','telescope'))))))
        d['trees']={'best':r['result']['tree'],'alternative':alt}
        v['best']=r['tree_check']['probability'];v['alternative']=m.tree_probability(m.grammar(r['rules']),alt)['probability']
        v['inside']=math.exp(r['result']['inside_log_probability']);v['finite']=r['branching_counterexample']['least_fixed_point'];v['partial']=r['branching_counterexample']['partial_mass']
    elif topic=='dependency-parsing':
        d['heads']={'crossing':r['preferred_nonprojective']['heads'],'projective':r['best_projective']['heads'],
                    'single':r['single_root']['heads'],'multiple':r['multiple_roots']['heads']}
        for k,field in [('all','attachment_all'),('masked','attachment_without_last')]:
            v[k+':uas']=r[field]['uas'];v[k+':las']=r[field]['las']
    else:
        for phase,key in [('before','before_bank_layers'),('after','after_bank_layers')]:
            distances=np.linalg.norm(np.array(r['queries'][0][key])-r['queries'][1][key],axis=1)
            for i,x in enumerate(distances):v[f'{phase}:{i}']=float(x)
        v.update(r['mapped_length_two_mass'])
        layers=np.array([[[1.,0.]],[[0.,2.]],[[2.,1.]]]);d['mixture']={'output':m.mix(layers,gamma=2.)[0],'gradient':m.mix_gradient(layers,np.array([[1.,-1.]]),gamma=2.)}
    return clean(d)


class Canvas:
    def __init__(self,w,h,title,desc):
        self.w=w;self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(desc)}</desc>',
          '<style>text{font-family:Arial,"Noto Sans CJK SC",sans-serif;font-size:14px;fill:#172b4d}.heading{font-size:19px;font-weight:700}.section{font-size:16px;font-weight:700}.small{font-size:12px;fill:#53657d}.mono{font-family:monospace;font-size:12px}</style>',
          '<defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6 Z" fill="#2563eb"/></marker></defs>',f'<rect width="{w}" height="{h}" rx="16" fill="#f5f8fd"/>']
    def text(self,x,y,value,cls='',anchor='start',attrs=''):
        self.parts.append(f'<text x="{x:.4f}" y="{y:.4f}" class="{cls}" text-anchor="{anchor}" {attrs}>{html.escape(str(value))}</text>')
    def line(self,x1,y1,x2,y2):self.parts.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#b1bfd0" fill="none"/>')
    def section(self,y,label):self.line(20,y-25,self.w-20,y-25);self.text(20,y,label,'section')
    def bar(self,y,label,value,maximum,key,color=BLUE):
        x=20;width=self.w-110;self.text(20,y,label,'small')
        self.parts.append(f'<rect x="{x}" y="{y+10}" width="{width}" height="10" rx="3" fill="#e0e7f1"/>')
        self.parts.append(f'<rect x="{x}" y="{y+10}" width="{width*value/maximum:.8f}" height="10" rx="3" fill="{color}" data-metric="{key}" data-value="{value}" data-maximum="{maximum}" data-track-width="{width}"/>')
        self.text(self.w-20,y+20,f'{value:.6f}','mono','end',f'data-label="{key}"')
    def trace(self,values,y,maximum,key='loss_trace'):
        x=45;w=self.w-70;h=110
        points=' '.join(f'{x+i*w/(len(values)-1):.8f},{y+h-h*v/maximum:.8f}' for i,v in enumerate(values))
        self.line(x,y,x,y+h);self.line(x,y+h,x+w,y+h)
        self.parts.append(f'<polyline points="{points}" fill="none" stroke="{BLUE}" stroke-width="2.5" data-trace="{key}" data-x="{x}" data-y="{y}" data-width="{w}" data-height="{h}" data-maximum="{maximum}"/>')
        self.text(x-8,y+5,maximum,'small','end');self.text(x-8,y+h+4,0,'small','end')
        self.text(x,y+h+20,0,'small');self.text(x+w,y+h+20,len(values)-1,'small','end')
    def tree(self,tree,y,key):
        def leaves(node):return 1 if len(node)==2 else leaves(node[1])+leaves(node[2])
        def depth(node):return 1 if len(node)==2 else 1+max(depth(node[1]),depth(node[2]))
        total=leaves(tree);step=(self.w-40)/total;bottom=y+depth(tree)*38
        def draw(node,first,level):
            count=leaves(node);x=20+(first+count/2)*step;top=y+level*38
            self.text(x,top,node[0],'small','middle',f'data-tree="{key}" data-node="{node[0]}"')
            if len(node)==2:self.line(x,top+5,x,bottom-14);self.text(x,bottom,node[1],'small','middle',f'data-leaf="{key}"')
            else:
                offset=first
                for child in node[1:]:
                    nc=leaves(child);cx=20+(offset+nc/2)*step;self.line(x,top+5,cx,top+25);draw(child,offset,level+1);offset+=nc
        draw(tree,0,0)
    def arcs(self,heads,y,key):
        n=len(heads);step=(self.w-60)/n
        for i in range(n+1):self.text(30+i*step,y+22,str(i),'mono','middle')
        for dep,head in enumerate(heads,1):
            # Height proportional to span keeps nested parabolas nested, including
            # arcs sharing an endpoint; an added constant creates false crossings.
            x1=30+head*step;x2=30+dep*step;height=abs(dep-head)*22
            self.parts.append(f'<path d="M{x1:.8f} {y} Q{(x1+x2)/2:.8f} {y-2*height} {x2:.8f} {y}" fill="none" stroke="{BLUE}" stroke-width="1.8" marker-end="url(#arrow)" data-arcs="{key}" data-head="{head}" data-dependent="{dep}"/>')
    def finish(self):return '\n'.join(self.parts+['</svg>'])+'\n'


def render(topic,d,zh,mobile):
    w=360 if mobile else 640;r=d['result'];v=d['metrics'];t=lambda en,cn:cn if zh else en
    title={'part-of-speech':t('One word, two decisions','一个词，两种判断'),'named-entity-recognition':t('Find the whole name','找到完整的名字'),
       'constituency-parsing':t('Two trees, one sentence','一个句子，两棵树'),'dependency-parsing':t('A parent is not a tree','有父节点，还不够'),
       'contextual-embeddings':t('Context changes a vector','语境改变词向量')}[topic]
    c=Canvas(w,1180,title,t('Computed from the article program; teaching examples only.','来自正文程序的真实计算，仅为教学例子。'));c.text(20,35,title,'heading')
    if topic=='part-of-speech':
        c.text(20,68,t('Known and unseen query words','已知词与未见词查询'),'small')
        for i,(words,hmm,base) in enumerate(zip(r['queries'],r['decoded'],r['majority'])):
            y=105+i*100;c.text(20,y,' '.join(words),'mono');c.text(20,y+27,'HMM: '+' / '.join(hmm['tags']),'mono');c.text(20,y+51,'Base: '+' / '.join(base),'mono')
        c.section(424,t('Token accuracy: toy queries','玩具查询的词元准确率'))
        for i,k in enumerate(['hmm','baseline']):c.bar(458+i*55,t('HMM' if i==0 else 'Majority baseline','HMM' if i==0 else '词频多数基线'),v[k],1,k,BLUE if i==0 else GRAY)
        c.section(578,t('Posterior for x y','x y 的逐位置后验'));c.text(20,606,t('Rows sum to 1; these are not path scores.','每个位置和为一，不是整条路径分数。'),'small')
        for i in range(2):
            for j,label in enumerate(['N','V']):
                k=f'post:{i}:{j}';c.bar(644+(i*2+j)*55,f'{i+1} / {label}',v[k],1,k,BLUE if j==0 else TEAL)
        c.section(896,t('Best path versus evidence','最佳路径与总证据'))
        for i,k in enumerate(['joint','evidence']):c.bar(932+i*62,t(k,'联合质量' if k=='joint' else '总证据'),v[k],.04,k)
        c.text(20,1083,'NV / Z = 18/23','mono');c.text(20,1114,t('Top bars:0–1; bottom bars:0–0.04.','上方标尺0—1，下方标尺0—0.04。'),'small');c.text(20,1144,t('These queries are not a held-out corpus.','这些查询不是保留测试语料。'),'small')
    elif topic=='named-entity-recognition':
        c.text(20,70,t('Four invented tokens; half-open spans.','四个虚构词元，区间左闭右开。'),'small');step=(w-40)/4
        for i,word in enumerate(r['training'][0]):c.text(20+(i+.5)*step,111,word,'mono','middle')
        for key,y,label in [('goldSpans',165,t('Gold','标准')),('shortSpans',240,t('Short prediction','截短预测'))]:
            c.text(20,y-20,label,'small')
            for start,end,kind in d[key]:
                x=20+start*step;ww=(end-start)*step
                c.parts.append(f'<rect x="{x}" y="{y}" width="{ww}" height="8" fill="{BLUE if kind=="PER" else TEAL}" data-span="{key}" data-start="{start}" data-end="{end}" data-kind="{kind}"/>')
                c.text(x+ww/2,y+28,kind,'small','middle')
        c.section(320,t('Count allowed paths','数清允许的路径'))
        for i,k in enumerate(['valid','all']):c.bar(352+i*60,t('BIO2:11' if i==0 else 'All:25','BIO2：11' if i==0 else '全部：25'),v[k],25,k)
        c.section(509,t('Training loss','训练损失'));trace=r['loss_trace'];c.text(20,540,f'{trace[0]:.6f} → {trace[-1]:.6f}','mono');c.trace(trace,560,4.5)
        c.section(749,t('More O tokens do not repair a name','更多O不能修好名字'))
        for i,(key,label) in enumerate([('short:accuracy','4 tokens / accuracy'),('long:accuracy','24 tokens / accuracy'),('short:f1','4 tokens / entity F1'),('long:f1','24 tokens / entity F1')]):
            c.bar(784+i*70,t(label,label.replace('tokens','词元').replace('accuracy','准确率').replace('entity','实体')),v[key],1,key,BLUE if 'accuracy' in key else ORANGE)
        c.text(20,1100,t('TP=1, FP=1, FN=1 in both cases.','两种情况均为TP=1、FP=1、FN=1。'),'small');c.text(20,1135,t('Path-count scale0–25; score scale0–1.','路径计数标尺0—25，评分标尺0—1。'),'small')
    elif topic=='constituency-parsing':
        c.text(20,73,t('PP → VP: tree probability ','PP接VP：树概率')+f'{v["best"]:.6f}','small');c.tree(d['trees']['best'],104,'best')
        c.section(373,t('Alternative: PP inside NP','另一棵树：PP在NP内'));c.text(20,402,t('Tree probability ','树概率')+f'{v["alternative"]:.7f}','small');c.tree(d['trees']['alternative'],434,'alternative')
        c.section(708,t('Two trees contribute to inside','两棵树共同贡献inside'))
        for i,k in enumerate(['best','alternative','inside']):c.bar(743+i*56,t(k,{'best':'最佳树','alternative':'另一棵树','inside':'inside总质量'}[k]),v[k],.0015,k,TEAL if k=='inside' else BLUE)
        c.section(955,t('Normalized rules can fail to finish','规则归一，未必结束'));c.text(20,984,'S → SS: .75; S → a: .25','mono')
        c.bar(1018,t('Finite trees:1/3','有限树：1/3'),v['finite'],1,'finite',ORANGE)
        c.bar(1082,t('Lengths1–10 only','仅长度1—10'),v['partial'],1,'partial',GRAY)
        c.text(20,1147,t('Inside scale0–0.0015; final scale0–1.','inside标尺0—0.0015，末图0—1。'),'small')
    elif topic=='dependency-parsing':
        c.text(20,73,t('Root0 is included in crossing checks.','根0也参与交叉检查。'),'small')
        c.text(20,106,t('Excluded crossing tree:','被排除的交叉树：')+f'{r["preferred_nonprojective"]["score"]:g}','section');c.arcs(d['heads']['crossing'],207,'crossing')
        c.text(20,285,t('Projective optimum:','投射最优：')+f'{r["best_projective"]["score"]:g}','section');c.arcs(d['heads']['projective'],386,'projective')
        c.section(474,t('Root policy changes the answer','根约定改变答案'))
        c.text(20,506,t('One child:','一个孩子：')+f'{r["single_root"]["score"]:g}','small');c.arcs(d['heads']['single'],592,'single')
        c.text(20,658,t('Multiple children:','多个孩子：')+f'{r["multiple_roots"]["score"]:g}','small');c.arcs(d['heads']['multiple'],745,'multiple')
        c.section(815,t('Head and label must both match','中心词与标签要同时匹配'))
        for i,k in enumerate(['all:uas','all:las','masked:uas','masked:las']):c.bar(851+i*64,t('All tokens' if k.startswith('all') else 'Last excluded','全部词元' if k.startswith('all') else '排除末词元')+' / '+k.split(':')[1].upper(),v[k],1,k,TEAL if 'las' in k else BLUE)
        c.text(20,1143,t('masked: final token excluded; scale0–1.','masked排除末词元，标尺0—1。'),'small')
    else:
        c.text(20,73,'river bank floods','mono');c.text(20,100,'central bank lends','mono')
        c.section(157,t('Same spelling; layer distances','同一拼写，各层距离'))
        for i in range(3):
            for j,phase in enumerate(['before','after']):
                k=f'{phase}:{i}';c.bar(194+(i*2+j)*57,t(f'Layer{i} / {phase}',f'第{i}层 / '+('训练前' if j==0 else '训练后')),v[k],.02,k,GRAY if j==0 else BLUE)
        c.text(20,553,t('Euclidean scale0–0.02; not quality.','欧氏距离标尺0—0.02，不代表质量。'),'small')
        c.section(610,t('Mean target loss','平均目标损失'));trace=r['loss_trace'];c.text(20,641,f'{trace[0]:.6f} → {trace[-1]:.6f}','mono');c.trace(trace,663,2.5)
        c.section(839,t('Sum over nine mapped sequences','对九条映射序列求和'))
        for i,k in enumerate(['forward','backward','product']):c.bar(875+i*63,t(k,{'forward':'前向','backward':'后向','product':'两方向乘积'}[k]),v[k],1,k,ORANGE if k=='product' else TEAL)
        c.text(20,1090,t('Each direction sums to1; product does not.','各方向和为1，乘积则不是。'),'small')
        c.text(20,1122,'mean([1,0],[0,2],[2,1]) × 2','mono');c.text(20,1151,t('Mixture output:[2,2]; no task training.','混合输出[2,2]，未训练下游任务。'),'small')
    return c.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        data=compute(topic,args.production);folder=ROOT/'public/examples/nlp'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            if not equivalent(data,json.loads(path.read_text())):raise ValueError(f'Changed numerical data must be preserved: {path}')
        else:
            with path.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
        for locale in ('en','zh'):
            for mobile in (False,True):(folder/(locale+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,data,locale=='zh',mobile))
        print(topic+': four SVGs from '+data['programSHA256'][:12])
if __name__=='__main__':main()
