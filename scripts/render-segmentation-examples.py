"""Original bilingual NLP figures computed from the exact article programs.

No upstream artwork. Stored numerical data is retained if equal and rejected if
it differs; --production selects published MDX after registration. SVG redraws
are intentional editorial changes and require subsequent visual checks.
"""
from pathlib import Path
import argparse, hashlib, html, json, math, re, types

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ['tokenization', 'stemming-lemmatization', 'ngram-models']
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--production', action='store_true')
args = parser.parse_args()


def equivalent(a, b):
    if isinstance(a, dict): return isinstance(b, dict) and a.keys() == b.keys() and all(equivalent(v, b[k]) for k, v in a.items())
    if isinstance(a, list): return isinstance(b, list) and len(a) == len(b) and all(equivalent(v, w) for v, w in zip(a, b))
    if isinstance(a, float): return isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
    return a == b


def compute(topic):
    path = ROOT / (f'src/content/articles/en/{topic}.mdx' if args.production else f'editorial/pending-010/{topic}/en.mdx')
    blocks = re.findall(r'```python\n(.*?)\n```', path.read_text(), re.S)
    if len(blocks) != 1: raise ValueError('One complete program required')
    code = blocks[0] + '\n'; module = types.ModuleType(topic)
    exec(compile(code, str(path), 'exec'), module.__dict__)
    result = module.demo()
    extra = {}
    if topic == 'tokenization':
        extra['offsetTrace'] = module.tokenize('Café 研究','whitespace')
    if topic == 'ngram-models':
        model = module.fit(result['training_sentences'],3,.5)
        extra['addHalfAfterBlueBirds'] = module.distribution(model,['blue','birds'])
    return {'programSHA256': hashlib.sha256(code.encode()).hexdigest(), 'result': result, 'figureDetails': extra,
            'scope': 'Original supplied strings, dictionary, finite lemma table and four training sentences. No natural-language benchmark.'}



class Canvas:
    def __init__(self, width, height, title, description):
        self.w = width; self.h = height
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
                      f'<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(description)}</desc>',
                      '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7" fill="#8494aa"/></marker></defs>',
                      '<style>text{font-family:Arial,"Noto Sans CJK SC",sans-serif;fill:#172b4d;font-size:14px}.small{font-size:12px;fill:#53657d}.heading{font-size:20px;font-weight:700}.section{font-size:16px;font-weight:700}.mono{font-family:monospace;font-size:13px}.edge{font-size:11px;paint-order:stroke;stroke:white;stroke-width:4px;stroke-linejoin:round}.blue{fill:#2563eb}.teal{fill:#087f8c}</style>',
                      f'<rect width="{width}" height="{height}" rx="16" fill="#f5f8fd"/>']

    def text(self, x, y, value, cls='', anchor='start', attrs=''):
        self.parts.append(f'<text x="{x:.2f}" y="{y:.2f}" class="{cls}" text-anchor="{anchor}" {attrs}>{html.escape(str(value))}</text>')

    def rect(self, x, y, w, h, fill='#fff', radius=6, attrs=''):
        self.parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{radius}" fill="{fill}" {attrs}/>')

    def line(self, x1, y1, x2, y2, color='#dce4ef', arrow=False, attrs=''):
        marker = ' marker-end="url(#arrow)"' if arrow else ''
        self.parts.append(f'<path d="M{x1:.2f} {y1:.2f} L{x2:.2f} {y2:.2f}" fill="none" stroke="{color}" stroke-width="1.5"{marker} {attrs}/>')

    def finish(self): return '\n'.join(self.parts + ['</svg>']) + '\n'


def token_figure(data, zh, mobile):
    r=data['result'];w=360 if mobile else 920;h=717 if mobile else 603
    c=Canvas(w,h,'边界与坐标' if zh else 'Where do the cuts go?',
             '程序算出的加权词典路径、严格跨度F1与UTF-8坐标。' if zh else 'Computed dictionary paths, exact-span F1 and UTF-8 coordinates.')
    c.text(20,34,'边界与坐标' if zh else 'Where do the cuts go?','heading')
    c.text(20,59,'给定词典与金标准；没有语料准确率主张。' if zh else 'Supplied dictionary and gold boundaries.','small')
    for i,(name,label) in enumerate([('longest','最长匹配' if zh else 'Longest first'),('optimal','动态规划' if zh else 'Minimum total')]):
        row=r['segmentations'][name];y=91+i*142
        c.rect(18,y,w-36,126)
        c.text(32,y+25,label,'section')
        c.text(w-32,y+25,f"F1 {r['declared_gold_scores'][name]['f1']:.0f}",'mono','end',f'data-score="{name}"')
        labels=[]
        for t in row['tokens']:
            a,b=t['codepoint_span'];labels.append(f"{t['text']} [{a},{b})")
        c.text(32,y+54,'  |  '.join(labels),'mono',attrs=f'data-path="{name}"')
        bw=w-145;value=row['total_cost']
        c.rect(32,y+77,bw,14,'#e4eaf3',2)
        c.rect(32,y+77,bw*value/5,14,'#2563eb' if i else '#8494aa',2,
               f'data-cost="{name}" data-value="{value}"')
        c.text(w-32,y+89,f'{value:g} / 5','mono','end')
        c.text(32,y+112,'总代价；标尺固定0—5' if zh else 'Total cost; fixed scale 0–5','small')
    y=398;c.text(20,y,'同一词元，两套偏移' if zh else 'One token, two offset units','section')
    trace=data['figureDetails']['offsetTrace']
    c.text(20,y+29,trace['raw'],'mono blue')
    headers=['词元','码点','UTF-8字节'] if zh else ['Token','Code points','UTF-8 bytes']
    xs=[20,116,232] if mobile else [20,300,600]
    for x,label in zip(xs,headers):c.text(x,y+61,label,'small')
    for i,row in enumerate(trace['tokens']):
        yy=y+93+i*33
        for x,value in zip(xs,[row['text'],str(row['codepoint_span']),str(row['utf8_span'])]):
            c.text(x,yy,value,'mono',attrs=f'data-offset-row="{i}"')
    if mobile:
        c.text(20,575,'Café：4码点，5字节。' if zh else 'Café: 4 code points, 5 bytes.','small')
        c.text(20,603,'195和169合起来才能解码为é。' if zh else 'Bytes 195 + 169 decode together as é.','small')
        c.line(20,626,w-20,626)
        c.text(20,655,'保留词元前的间隙，才能重建原文。' if zh else 'Keep gaps to reconstruct the raw text.','small')
        c.text(20,684,'能还原，不代表边界适合任务。' if zh else 'Round trips do not prove good cuts.','small')
    else:
        c.text(20,565,'Café：4码点、5字节；保留间隙才能还原，能还原不代表边界适合任务。' if zh else 'Café:4 code points,5 bytes. Preserve gaps; round trips do not establish boundary quality.','small')
    return c.finish()


def morphology_figure(data,zh,mobile):
    r=data['result'];w=360 if mobile else 920;h=866 if mobile else 601
    c=Canvas(w,h,'后缀规则与词形歧义' if zh else 'Follow the suffix rules',
             '1980 Porter逐阶段实际输出与有限词形表；同词性仍可能有两个基本形式。' if zh else 'Actual1980 Porter stages and a finite lexicon; POS can leave two lemma candidates.')
    c.text(20,34,'后缀规则与词形歧义' if zh else 'Follow the suffix rules','heading')
    c.text(20,59,'1980规则；没有后来加入的扩展。' if zh else '1980 rules; no later extensions.','small')
    c.text(20,91,r['trace']['raw'],'mono blue')
    xs=[20,85,274] if mobile else [20,100,350]
    for x,label in zip(xs,['步骤','结果','m'] if zh else ['Stage','Result','m']):c.text(x,121,label,'small')
    for i,row in enumerate(r['trace']['stages']):
        y=147+i*38
        c.rect(18,y-17,324 if mobile else 390,30,'#e8f0ff' if row['changed'] else '#fff',4,
               f'data-stage="{row["step"]}" data-changed="{str(row["changed"]).lower()}"')
        for x,value in zip(xs,[row['step'],row['after'],row['measure_after']]):c.text(x,y+3,value,'mono')
    x=20 if mobile else 454;y=490 if mobile else 118
    c.text(x,y,'同词干，不同词' if zh else 'One stem, different words','section')
    for i,word in enumerate(r['collisions']['univers']):
        c.text(x,y+32+i*30,word+' → univers','mono blue')
    y+=105;c.text(x,y,'知道是动词，仍有歧义' if zh else 'VERB still leaves two lemmas','section')
    c.text(x,y+33,'saw → '+ ' / '.join(t['lemma'] for t in r['ambiguous_even_with_pos']),'mono')
    c.text(x,y+61,'they saw wood / they saw the comet','small')
    y+=109;c.text(x,y,'没有候选 ≠ 没有基本形式' if zh else 'No entry ≠ no possible lemma','section')
    c.text(x,y+33,'unlistedword → []','mono')
    c.text(x,y+61,'这里的词形表是有限的给定表。' if zh else 'This supplied lexicon is finite.','small')
    c.text(20,h-20,'蓝行标出发生变换的步骤；m不是音节数。' if zh else ('Blue rows changed; m is not syllables.' if mobile else 'Blue rows changed. The measure m is not a syllable count.'),'small')
    return c.finish()


def ngram_figure(data,zh,mobile):
    r=data['result'];p=data['figureDetails']['addHalfAfterBlueBirds'];w=360 if mobile else 920;h=723 if mobile else 676
    c=Canvas(w,h,'平滑把概率分给谁？' if zh else 'Where does smoothing send mass?',
             '四句原创训练语料；blue birds后加半概率，含一次EOS的句子概率。' if zh else 'Four invented training sentences; add-half after blue birds and complete-sentence probabilities including one EOS.')
    # Shorter heading protects narrow layouts without shrinking the text.
    c.text(20,34,'平滑把概率分给谁？' if zh else 'Where does the mass go?','heading')
    c.text(20,59,'4句训练 · 16预测事件 · 词表9项' if zh else '4 sentences · 16 events · vocabulary 9','small')
    c.text(20,94,'历史：blue birds，α=0.5' if zh else 'History: blue birds, α=0.5','section')
    labels=[('fly',p['fly']),('sing',p['sing']),('EOS',p['</s>']),('UNK',p['<unk>']),('其余5项' if zh else 'Other 5',sum(v for k,v in p.items() if k not in ['fly','sing','</s>','<unk>']))]
    barw=w-160
    for i,(label,value) in enumerate(labels):
        y=122+i*32;c.text(20,y+11,label,'mono');c.rect(99,y,barw,12,'#e4eaf3',2)
        c.rect(99,y,barw*value,12,'#2563eb',2,f'data-mass-index="{i}" data-value="{value}"')
        c.text(w-20,y+11,f'{round(value*11)}/11','mono','end')
    c.text(20,308,'MLE：fly为1，其余为0。' if zh else 'MLE: fly gets 1; others get 0.','small')
    c.text(20,334,'加半后总和仍为1；fly也让出概率。' if zh else 'The total stays 1; fly gives up mass.','small')
    c.line(20,355,w-20,355)
    c.text(20,385,'完整句子概率（计入EOS）' if zh else 'Sentence probability, with EOS','section')
    xs=[20,162,227,292] if mobile else [20,390,570,750]
    for x,label in zip(xs,['句子','2阶','3阶','3阶+½'] if zh else ['Sentence','2-MLE','3-MLE','3+½']):c.text(x,416,label,'small')
    rows=[('seen','red…fly'),('recombined','blue…sing'),('unknown','green…fly')]
    for i,(condition,label) in enumerate(rows):
        y=450+i*36;c.text(xs[0],y,label,'mono')
        for j,name in enumerate(['bigram_mle','trigram_mle','trigram_add_half']):
            score=r['results'][name]['test_scores'][condition];value=score['probability']
            text=f'{value:.5f}'.lstrip('0') if name.endswith('half') else ('0' if value==0 else ('1/3' if condition=='seen' and j==0 else '1/4' if condition=='seen' else '1/12'))
            c.text(xs[j+1],y,text,'mono blue' if value else 'mono',attrs=f'data-probability="{name}:{condition}" data-value="{value}"')
    y=579;c.text(20,y,'red | birds | fly | EOS → 4个事件' if zh else 'red | birds | fly | EOS → 4 events','mono')
    c.text(20,y+32,'P=1/3 → PP=3^(1/4)≈1.3161','mono blue')
    c.text(20,y+62,'省略EOS或更换UNK，比较对象就变了。' if zh else 'Changing EOS or UNK changes the score.','small')
    if mobile:c.text(20,h-22,'省略号只缩写表头，不改变评分输入。' if zh else '… abbreviates labels, not scored inputs.','small')
    return c.finish()


renderers={'tokenization':token_figure,'stemming-lemmatization':morphology_figure,'ngram-models':ngram_figure}
for topic in TOPICS:
    data=compute(topic);folder=ROOT/'public/examples/nlp'/topic;folder.mkdir(parents=True,exist_ok=True)
    path=folder/'data.json'
    if path.exists():
        if not equivalent(data,json.loads(path.read_text())):raise ValueError(f'Preserve changed numerical data: {path}')
    else:path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    for locale in ['zh','en']:
        for mobile in [False,True]:
            (folder/(locale+('-mobile' if mobile else '')+'.svg')).write_text(renderers[topic](data,locale=='zh',mobile))
    print(f'{topic}: four SVGs from {data["programSHA256"][:12]}')
