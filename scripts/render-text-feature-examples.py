"""Original bilingual figures computed from the exact 010aa MDX programs.

Numerical data is never silently replaced. SVG redraws require visual checking.
Use --production after publication; default reads complete written drafts.
"""
from pathlib import Path
import argparse, hashlib, html, json, math, re, types

ROOT=Path(__file__).resolve().parents[1]
TOPICS=('bag-of-words','tf-idf','smoothing-language-models')
BLUE='#2563eb';TEAL='#087f8c';GRAY='#8494aa';RED='#b54735'


def equivalent(a,b):
    if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(equivalent(v,b[k]) for k,v in a.items())
    if isinstance(a,list):return isinstance(b,list) and len(a)==len(b) and all(equivalent(v,w) for v,w in zip(a,b))
    if isinstance(a,float):return isinstance(b,(int,float)) and math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12)
    return a==b


def compute(topic,production=False):
    path=ROOT/(f'src/content/articles/en/{topic}.mdx' if production else f'editorial/pending-010/drafts-010aa/{topic}/en.mdx')
    blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
    if len(blocks)!=1:raise ValueError('Expected one complete MDX program')
    code=blocks[0]+'\n';module=types.ModuleType(topic)
    exec(compile(code,str(path),'exec'),module.__dict__)
    result=module.demo()
    return {'programSHA256':hashlib.sha256(code.encode()).hexdigest(),'result':result,
            'scope':'Original tiny token collections, exact count/weight examples. Entry counts are not bytes; retrieval scores are not measured relevance; backoff scores are not probabilities.'}


class Canvas:
    def __init__(self,w,h,title,desc):
        self.w=w;self.h=h
        self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(desc)}</desc>',
            '<style>text{font-family:Arial,"Noto Sans CJK SC",sans-serif;font-size:14px;fill:#172b4d}.heading{font-size:20px;font-weight:700}.section{font-size:16px;font-weight:700}.small{font-size:12px;fill:#53657d}.mono{font-family:monospace;font-size:13px}.blue{fill:#2563eb}.teal{fill:#087f8c}</style>',
            f'<rect width="{w}" height="{h}" rx="16" fill="#f5f8fd"/>']
    def text(self,x,y,value,cls='',anchor='start',attrs=''):
        self.parts.append(f'<text x="{x:.3f}" y="{y:.3f}" class="{cls}" text-anchor="{anchor}" {attrs}>{html.escape(str(value))}</text>')
    def rect(self,x,y,w,h,fill='#fff',attrs=''):
        self.parts.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.6f}" height="{h:.3f}" rx="3" fill="{fill}" {attrs}/>')
    def line(self,x1,y1,x2,y2,attrs=''):
        self.parts.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#a9b8cb" fill="none" {attrs}/>')
    def bar(self,x,y,w,value,maximum,color,key):
        if not 0<=value<=maximum:raise ValueError((key,value,maximum))
        self.rect(x,y,w,10,'#e0e7f1',f'data-track="{key}"')
        self.rect(x,y,w*value/maximum,10,color,f'data-bar="{key}" data-value="{value}" data-maximum="{maximum}"')
    def finish(self):return '\n'.join(self.parts+['</svg>'])+'\n'


def bow(data,zh,mobile):
    r=data['result'];w=360 if mobile else 920;h=885 if mobile else 730
    c=Canvas(w,h,'词袋留下了什么' if zh else 'What survives the bag?',
        '实际词频矩阵、CF/DF、词序碰撞和CSR条目数；不是字节基准。' if zh else 'Computed counts, CF/DF, order collisions and CSR entry counts; not a byte benchmark.')
    c.text(20,34,'词袋留下了什么' if zh else 'What survives the bag?','heading')
    c.text(20,60,'4篇虚构文档；词表只用训练数据。' if zh else '4 invented training documents.','small')
    vocab=[f[0] for f in r['vocabulary']]
    if mobile:
        c.text(20,87,' · '.join(f'{i} {t}' for i,t in enumerate(vocab[:3])),'mono')
        c.text(20,110,' · '.join(f'{i+3} {t}' for i,t in enumerate(vocab[3:])),'mono')
    else:c.text(20,89,' / '.join(' '.join(row) for row in r['training']),'small')
    xs=[111+j*39 for j in range(6)] if mobile else [150+j*116 for j in range(6)]
    for j,x in enumerate(xs):c.text(x,149,str(j) if mobile else vocab[j],'small','middle')
    for i,row in enumerate(r['dense_counts']):
        y=184+42*i;c.text(20,y,f'd{i}','mono')
        for j,(x,value) in enumerate(zip(xs,row)):
            c.rect(x-17,y-23,34,32,'#dce9ff' if value else '#fff')
            c.text(x,y,value,'mono','middle',f'data-cell="{i}:{j}"')
    for i,(key,label) in enumerate([('collection_frequency','CF'),('document_frequency','DF')]):
        y=365+34*i;c.text(20,y,label,'mono')
        for j,(x,value) in enumerate(zip(xs,r[key])):c.text(x,y,value,'mono blue','middle',f'data-frequency="{label}:{j}"')
    c.text(20,429,'pilots：4次，分布在3篇文档。' if zh else 'pilots: 4 occurrences in 3 documents.','small')
    c.line(20,450,w-20,450)
    c.text(20,480,'换角色，向量仍相同' if zh else 'A role swap disappears','section')
    c.text(20,508,'nurses train pilots','mono');c.text(20,532,'pilots train nurses','mono')
    c.text(w-20,520,'d0 = d1','mono blue','end',f'data-collision="unigram" data-equal="{str(r["unigram_role_swap_equal"]).lower()}"')
    y=570;c.text(20,y,'bigram也会丢掉全局顺序' if zh else 'Bigrams can still lose global order','section')
    c.text(20,y+29,'abaca / acaba → ab, ba, ac, ca','mono',attrs=f'data-collision="bigram" data-equal="{str(r["bigram_walk_collision"]["counts"][0]==r["bigram_walk_collision"]["counts"][1]).lower()}"')
    if mobile:
        c.line(20,624,w-20,624);y=653
        c.text(20,y,'本例存储条目数（不是字节）' if zh else 'Stored entries, not bytes','section')
        for i,(label,key,color) in enumerate([('Dense','dense_cells',GRAY),('CSR','csr_numeric_entries',BLUE)]):
            yy=y+34+i*41;value=r['storage'][key]
            c.text(20,yy+9,label,'mono');c.bar(98,yy,182,value,30,color,key)
            c.text(330,yy+10,value,'mono','end',f'data-storage="{key}"')
        c.text(20,788,'CSR = 11值 + 11列号 + 5指针' if zh else 'CSR = 11 values + 11 indices + 5 ptrs','small')
        c.text(20,814,'标尺0—30项；词表和对象另占空间。' if zh else 'Scale 0–30; object overhead is extra.','small')
        c.text(20,845,'稀疏不保证小矩阵更省内存。' if zh else 'Sparse can cost more on tiny matrices.','small')
    else:
        c.text(20,641,'本例：稠密24格；CSR为11值+11列号+5指针=27项。' if zh else 'Here: 24 dense cells; CSR = 11 values + 11 indices + 5 pointers = 27 entries.','small')
        for i,(key,color) in enumerate([('dense_cells',GRAY),('csr_numeric_entries',BLUE)]):
            yy=662+i*24;c.bar(20,yy,360,r['storage'][key],30,color,key)
            c.text(410,yy+9,f'{("稠密单元" if zh else "Dense cells") if key=="dense_cells" else ("CSR条目" if zh else "CSR entries")}: {r["storage"][key]}','mono',attrs=f'data-storage="{key}"')
        c.text(890,686,'0–30','small','end')
    return c.finish()


def tfidf(data,zh,mobile):
    r=data['result'];w=360 if mobile else 920;h=1030 if mobile else 1000
    c=Canvas(w,h,'你选的是哪种权重' if zh else 'Which weight do you mean?',
        '同一参考集合的两种IDF、查询余弦与参考集合变化；不是相关性评测。' if zh else 'Two IDF conventions, query cosine and changed reference statistics; no relevance benchmark.')
    c.text(20,34,'你选的是哪种权重' if zh else 'Which weight do you mean?','heading')
    c.text(20,61,'N=4；蓝色纯log，青色平滑加一。' if zh else 'N=4; pure log vs smoothed plus one.','small')
    x1,x2=(121,233) if mobile else (270,610);bw=83 if mobile else 210
    c.text(20,99,'词项 / DF' if zh else 'Term / DF','small')
    c.text(x1,99,'IR log','small');c.text(x2,99,'Smooth +1','small')
    base=r['variants']['ir-book']['model'];smooth=r['variants']['sklearn-smooth']['model']
    for i,t in enumerate(base['vocabulary']):
        y=130+65*i;c.text(20,y+9,t,'mono');c.text(20,y+30,f'df={base["document_frequency"][i]}','small')
        for x,model,color,key in [(x1,base,BLUE,'ir'),(x2,smooth,TEAL,'smooth')]:
            value=model['idf_weights'][i];c.bar(x,y,bw,value,3,color,f'idf:{key}:{t}')
            c.text(x,y+33,f'{value:.4f}','mono',attrs=f'data-idf="{key}:{t}"')
    c.text(20,471,'所有条形共用0—3标尺；ln为自然对数。' if zh else 'All bars: scale 0–3; natural logarithms.','small')
    c.line(20,493,w-20,493)
    c.text(20,525,'只查guide，会怎样？' if zh else 'Query only guide','section')
    zero=r['variants']['ir-book']['common_query']['status']=='zero_query'
    c.text(20,553,'IR：零向量，不给排名。' if zh else 'IR: zero vector; no ranking.','mono',attrs=f'data-zero-query="{str(zero).lower()}"')
    c.text(20,580,'Smooth +1：权重1，查询非零。' if zh else 'Smooth +1: weight 1; nonzero query.','small')
    c.text(20,622,'同坐标下比较方向' if zh else 'Compare directions','section')
    c.text(20,652,'d0: [orbit, satellite] = [2ln2, ln4]','small')
    c.text(20,678,'q:  [orbit, satellite] = [ln2, ln4]','small')
    score=next(v['score'] for v in r['variants']['ir-book']['ranking']['results'] if v['document']==0)
    c.text(20,708,f'cos(q,d0) = {score:.6f}','mono blue',attrs=f'data-cosine="{score}"')
    c.text(20,736,'原始点积与归一化点积不同。' if zh else 'Raw dot and normalized dot differ.','small')
    c.line(20,755,w-20,755)
    c.text(20,788,'加入4篇satellite后重新拟合' if zh else 'Refit after 4 satellite documents','section')
    shift=r['reference_shift']
    for i,t in enumerate(['satellite','orbit']):
        index=shift['vocabulary'].index(t);old=shift['old_idf'][index];new=shift['new_idf'][index]
        c.text(20,823+32*i,f'{t}: {old:.4f} → {new:.4f}','mono',attrs=f'data-shift="{t}" data-old="{old}" data-new="{new}"')
    c.text(20,905,'原文不变，参考统计变了；旧模型不自动更新。' if zh else 'Same texts, changed reference statistics.','small')
    c.text(20,932,'词表、IDF和评分政策须一起版本化。' if zh else 'Version vocabulary, IDF and scoring policy.','small')
    c.text(20,962,'该例没有相关性标签或检索质量分数。' if zh else 'No relevance labels or quality score here.','small')
    return c.finish()


def smoothing(data,zh,mobile):
    r=data['result'];w=360 if mobile else 920;h=1200 if mobile else 1160
    c=Canvas(w,h,'概率分给了谁' if zh else 'Follow the probability',
        '12句原创训练数据：前驱种类、条件概率及未归一化回退质量。' if zh else '12 invented training sentences: predecessor types, conditional probabilities and unnormalized backoff mass.')
    c.text(20,34,'概率分给了谁' if zh else 'Follow the probability','heading')
    c.text(20,61,(f'12句 · {r["events"]}个事件 · V={len(r["vocabulary"])}' if zh else f'12 sentences · {r["events"]} events · V={len(r["vocabulary"])}'),'small')
    c.text(20,98,'出现多次，还是接在不同词后？' if zh else 'Repeated, or used in many contexts?','section')
    x1,x2=(111,235) if mobile else (270,610);bw=90 if mobile else 220
    c.text(x1,128,'出现次数' if zh else 'Occurrences','small');c.text(x2,128,'前驱种类' if zh else 'Predecessors','small')
    for i,t in enumerate(['quay','route']):
        y=154+i*56;c.text(20,y+9,t,'mono')
        for x,key,color in [(x1,'unigram_counts',GRAY),(x2,'predecessor_types',BLUE)]:
            value=r[key][t];c.bar(x,y,bw,value,8,color,f'count:{key}:{t}')
            c.text(x,y+31,value,'mono',attrs=f'data-count="{key}:{t}"')
    c.text(20,278,'两列同用0—8标尺；计数对象不同。' if zh else 'Both scales 0–8; different count units.','small')
    c.line(20,299,w-20,299)
    c.text(20,332,'在old之后：同一词表' if zh else 'After old: one shared vocabulary','section')
    c.text(20,360,'α=λ=D=0.5；β=0.4' if zh else 'alpha = lambda = D = 0.5; beta = 0.4','small')
    cols=[20,208,310] if mobile else [20,480,770]
    for x,label in zip(cols,['方法','route','quay'] if zh else ['Method','route','quay']):c.text(x,395,label,'small','end' if x!=20 else 'start')
    labels={'mle':'MLE','add-k':'Add-k','interpolation':'JM','witten-bell':'Witten-Bell','absolute':'Absolute','kneser-ney':'KN (1 discount)','stupid-backoff':'Stupid Backoff'}
    for i,(method,label) in enumerate(labels.items()):
        row=r['after_old'][method];y=428+i*35
        c.text(20,y,label,'mono')
        for x,t in zip(cols[1:],['route','quay']):
            c.text(x,y,row['exact_values'][t],'mono blue' if method=='kneser-ney' else 'mono','end',f'data-weight="{method}:{t}"')
    c.text(20,693,'KN：单折扣插值bigram；非修改版。' if zh else 'KN: interpolated bigram, one discount.','small')
    c.line(20,716,w-20,716)
    c.text(20,749,'全词表上的总和' if zh else 'Sum over every target','section')
    c.text(20,777,'固定标尺0—1.5；竖线位于1。' if zh else 'Fixed scale 0–1.5; vertical marker at 1.','small')
    bx=147 if mobile else 285;barw=141 if mobile else 420
    for i,method in enumerate(['mle','kneser-ney','stupid-backoff']):
        row=r['after_old'][method];y=808+i*53;c.text(20,y+9,labels[method],'small')
        c.bar(bx,y,barw,row['total_mass'],1.5,RED if method=='stupid-backoff' else BLUE,f'mass:{method}')
        c.line(bx+barw/1.5,y-5,bx+barw/1.5,y+17,'stroke-dasharray="3 2"')
        c.text(w-20,y+33,row['exact_mass'],'mono','end',f'data-mass="{method}"')
    c.text(20,989,'61/45不是概率总和，不能直接算PP。' if zh else '61/45 is not normalized; no direct PP.','small')
    c.text(20,1017,'取对数不会自动完成归一化。' if zh else 'Taking logs does not normalize scores.','small')
    c.line(20,1039,w-20,1039)
    c.text(20,1071,'预留UNK ≠ 训练过UNK' if zh else 'Reserved UNK can get zero mass','section')
    c.text(20,1101,'默认未见UNK；min_count=2产生3次UNK。' if zh else 'min_count=2 trains 3 UNK targets.','small')
    c.text(20,1128,'词表变化时，困惑度的比较对象也变了。' if zh else 'A changed vocabulary changes scored events.','small')
    return c.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    renderers={'bag-of-words':bow,'tf-idf':tfidf,'smoothing-language-models':smoothing}
    for topic in TOPICS:
        data=compute(topic,args.production);folder=ROOT/'public/examples/nlp'/topic;folder.mkdir(parents=True,exist_ok=True)
        path=folder/'data.json'
        if path.exists():
            if not equivalent(data,json.loads(path.read_text())):raise ValueError(f'Preserve changed numerical data: {path}')
        else:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
        for locale in ('en','zh'):
            for mobile in (False,True):
                (folder/(locale+('-mobile' if mobile else '')+'.svg')).write_text(renderers[topic](data,locale=='zh',mobile))
        print(f'{topic}: four SVGs from {data["programSHA256"][:12]}')


if __name__=='__main__':main()
