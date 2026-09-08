"""Original bilingual NLP figures computed from the exact article programs.

No upstream artwork. Stored numerical data is retained if equal and rejected if
it differs; --production selects published MDX after registration. SVG redraws
are intentional editorial changes and require subsequent visual checks.
"""
from pathlib import Path
import argparse, hashlib, html, json, math, re, types

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ['nlp-overview', 'linguistic-structure', 'text-normalization']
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
    if topic == 'text-normalization':
        raw = result['offset_example']['raw']; norm = result['offset_example']['normalized']
        extra = {'spanCharacters': {'raw': list(raw), 'normalized': list(norm)},
                 'canonicalPair': [{'raw': s, 'nfc': module.key(s), 'codePoints': len(s)} for s in ['Café', 'Cafe\u0301']]}
    return {'programSHA256': hashlib.sha256(code.encode()).hexdigest(), 'result': result, 'figureDetails': extra,
            'scope': 'Original small calculations from the complete article program. Not a real-corpus benchmark, trained parser or Unicode17 implementation.'}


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


def task_figure(data, zh, mobile):
    result = data['result']; width = 360 if mobile else 920; height = 640 if mobile else 520
    c = Canvas(width, height, '一个模型，三个条件' if zh else 'One model, three conditions',
               '原创合成英语任务：两种政策的准确率及有限表示上限。' if zh else 'Original synthetic English task: two policies, accuracy and finite representation ceilings.')
    c.text(20, 33, '一个模型，三个条件' if zh else 'One model, three conditions', 'heading')
    c.text(20, 58, f"{result['training_rows']}句训练 · 每条件16句测试" if zh else f"{result['training_rows']} training rows · 16 test rows per condition", 'small')
    c.rect(20, 81, 12, 12, '#2563eb', 2); c.text(39, 92, '词袋' if zh else 'Bag', 'small')
    c.rect(151, 81, 12, 12, '#087f8c', 2); c.text(170, 92, '末分句' if zh else 'Last clause', 'small')
    c.text(width-20, 92, '准确率' if zh else 'Accuracy', 'small', 'end')
    left = 20; top = 123; area = width - 40; barwidth = area - 64
    labels = [('plain', '普通' if zh else 'Plain'), ('contrast', '转折' if zh else 'Contrast'), ('negation', '否定' if zh else 'Negation')]
    for i, (condition, label) in enumerate(labels):
        y = top + i * 99
        c.text(left, y, label, 'section')
        for j, (policy, color) in enumerate([('bag', '#2563eb'), ('last-clause', '#087f8c')]):
            value = result['results'][policy][condition]['accuracy']; yy = y + 14 + j * 26
            c.rect(left, yy, barwidth, 13, '#e4eaf3', 2)
            c.rect(left, yy, barwidth * value, 13, color, 2,
                   f'data-condition="{condition}" data-policy="{policy}" data-value="{value}"')
            c.text(left + barwidth + 12, yy + 12, f'{value:.2f}', 'mono')
    y = 440; c.line(20, y-14, width-20, y-14)
    c.text(20, y+8, '转折条件的表示上限' if zh else 'Contrast: representation ceiling', 'section')
    for i, (policy, label) in enumerate([('bag', '词袋' if zh else 'Bag'), ('last-clause', '末分句' if zh else 'Last clause')]):
        item = result['contrast_bounds'][policy]
        if mobile: x = 20; yy = y + 42 + i*42
        else: x = 20 + i*430; yy = y+42
        c.text(x, yy, f"{label}: {item['best_deterministic_accuracy']:.2f}", 'mono')
        c.text(x+163 if not mobile else x+163, yy, f"{item['groups']}个特征组" if zh else f"{item['groups']} feature groups", 'small')
    if mobile:
        c.text(20, 584, '命中转折规则，不等于理解否定。' if zh else 'Contrast succeeds. Negation still fails.', 'small')
        c.text(20, 611, '准确率标尺固定为0到1；只限此合成集。' if zh else 'Scale: 0–1. Synthetic inputs only.', 'small')
    return c.finish()


def dependency_panel(c, result, name, x, y, width, zh):
    item = result['readings'][name]; heads = item['heads']; relations = item['relations']; words = item['constituency']['tokens']
    root = item['dependency']['root']; children = {i: [] for i in range(len(heads))}
    for i, h in enumerate(heads):
        if h != -1: children[h].append(i)
    leaves = []; depth = {}; positions = {}
    def assign(i, d):
        depth[i] = d
        if not children[i]: leaves.append(i)
        for child in children[i]: assign(child, d+1)
    assign(root, 0)
    for j, i in enumerate(leaves): positions[i] = x + 26 + (j+.5)*(width-52)/len(leaves)
    def parent_position(i):
        if i not in positions: positions[i] = sum(parent_position(child) for child in children[i])/len(children[i])
        return positions[i]
    parent_position(root)
    c.rect(x, y, width, 311)
    title = ('动词附着' if zh else 'Verb attachment') if name == 'verb_attachment' else ('名词附着' if zh else 'Noun attachment')
    c.text(x+14, y+25, title, 'section')
    c.text(x+14, y+47, f"最大深度 {item['dependency']['maximum_depth']} · 词间边 {item['dependency']['word_edges']}" if zh else f"Depth {item['dependency']['maximum_depth']} · {item['dependency']['word_edges']} word edges", 'small')
    yy = lambda i: y + 85 + 58*depth[i]
    for i, h in enumerate(heads):
        if h == -1: continue
        c.line(positions[h], yy(h)+10, positions[i], yy(i)-18, '#2563eb' if i==6 else '#8494aa', True,
               f'data-reading="{name}" data-head="{h}" data-dependent="{i}" data-relation="{relations[i]}"')
        c.text((positions[h]+positions[i])/2+3, (yy(h)+yy(i))/2-2, relations[i], 'edge')
    for i, word in enumerate(words):
        length = max(34, len(word)*7.5+10)
        c.rect(positions[i]-length/2, yy(i)-16, length, 25, '#e8f0ff' if i in [root,6] else '#f2f5fa', 4)
        c.text(positions[i], yy(i)+1, word, 'mono', 'middle', f'data-node="{name}-{i}"')
    c.text(x+14, y+294, '箭头：中心词 → 从属词' if zh else 'Arrows: head → dependent', 'small')


def structure_figure(data, zh, mobile):
    r = data['result']; width = 360 if mobile else 920; height = 927 if mobile else 586
    c = Canvas(width, height, '相同的词，不同的结构' if zh else 'Same words, different structure',
               '两种给定的依存分析与受限英语Number特征交集；不是解析器预测。' if zh else 'Two supplied dependency analyses and restricted English Number intersections; not parser predictions.')
    c.text(20, 33, '相同的词，不同的结构' if zh else 'One sentence, two trees', 'heading')
    c.text(20, 57, '7词元 · 2种给定分析 · 蓝边为drone附着' if zh else '7 tokens · blue edge: drone', 'small')
    for i, name in enumerate(['verb_attachment', 'noun_attachment']):
        dependency_panel(c, r, name, 18 if mobile else 20+i*450, 77+i*330 if mobile else 77, 324 if mobile else 430, zh)
    y = 763 if mobile else 423
    c.text(20, y, '有限词表中的Number约束' if zh else 'Number in the miniature lexicon', 'section')
    for i, (phrase, readings) in enumerate(r['agreement'].items()):
        label = readings[0]['Number'][0] if readings else ('无读法' if zh else 'no reading')
        xx = 20 if mobile else 20+(i%2)*450; yy = y+30+(i if mobile else i//2)*30
        c.text(xx, yy, phrase, 'mono'); c.text(xx+139, yy, '→ '+label, 'mono blue')
    c.text(20, height-18, '给定结构不自动确定工具、拥有或指称。' if zh else 'Supplied trees; meaning stays unresolved.', 'small')
    return c.finish()


def offset_row(c, chars, span, x, y, cell, label, which):
    c.text(x, y, label, 'small')
    for i, char in enumerate(chars):
        selected = span[0] <= i < span[1]
        c.text(x+(i+.5)*cell, y+20, i, 'small', 'middle')
        c.rect(x+i*cell, y+27, cell-2, 30, '#dbeafe' if selected else '#eef2f7', 3,
               f'data-span-row="{which}" data-index="{i}" data-selected="{str(selected).lower()}"')
        c.text(x+(i+.5)*cell-1, y+48, '·' if char==' ' else char, 'mono', 'middle')


def normalization_figure(data, zh, mobile):
    r = data['result']; width = 360 if mobile else 920; height = 891 if mobile else 782
    c = Canvas(width, height, '合并了什么，移动了什么？' if zh else 'What merged? What moved?',
               '18个原创字符串的碰撞计数、实际码点跨度与NFC拼接反例。' if zh else 'Collision counts for18 original strings, actual code-point spans and an NFC concatenation counterexample.')
    c.text(20, 33, '合并了什么，移动了什么？' if zh else 'What merged? What moved?', 'heading')
    c.text(20, 58, f"实际UCD {r['unicode_database']} · 18个不同原串" if zh else f"Actual UCD {r['unicode_database']} · 18 distinct raw strings", 'small')
    labels = [('canonical','NFC'), ('compatibility','NFKC'), ('search_policy','NFKC + fold + space')]
    barwidth = width-99
    for i, (policy, label) in enumerate(labels):
        a = r['audits'][policy]; y=101+i*64
        c.text(20, y, label, 'mono')
        c.rect(20, y+11, barwidth, 14, '#e4eaf3', 2)
        c.rect(20, y+11, barwidth*a['distinct_keys']/a['distinct_raw'], 14, '#2563eb', 2,
               f'data-policy="{policy}" data-keys="{a["distinct_keys"]}" data-raw="{a["distinct_raw"]}"')
        c.text(20+barwidth+10, y+24, f"{a['distinct_keys']}/18", 'mono')
    c.text(20, 287, '键变少，不自动等于任务变好。' if zh else 'Fewer keys ≠ better task performance.', 'small')
    c.line(20, 307, width-20, 307)
    c.text(20, 340, '原偏移失效：ß变成ss' if zh else 'Offset shift: ß becomes ss', 'section')
    e = r['offset_example']; cell = 25 if mobile else 43
    offset_row(c, data['figureDetails']['spanCharacters']['raw'], e['raw_codepoint_span'], 20, 372, cell,
               '原文 [7,11)' if zh else 'Raw [7,11)', 'raw')
    offset_row(c, data['figureDetails']['spanCharacters']['normalized'], e['normalized_codepoint_span'], 20, 470, cell,
               '折叠后 [8,12)' if zh else 'After folding [8,12)', 'normalized')
    if mobile:
        c.text(20, 557, '旧跨度 → '+repr(e['wrong_slice_if_reused']) if zh else 'Old span → '+repr(e['wrong_slice_if_reused']), 'mono')
        c.text(20, 582, '新跨度 → '+repr(e['correct_slice']) if zh else 'New span → '+repr(e['correct_slice']), 'mono blue')
        c.text(20, 608, '·代表空格；标注单位是码点。' if zh else '· marks space; offsets count code points.', 'small')
        y=660
    else:
        c.text(20, 566, '旧跨度 → '+repr(e['wrong_slice_if_reused']) if zh else 'Old span → '+repr(e['wrong_slice_if_reused']), 'mono')
        c.text(360, 566, '新跨度 → '+repr(e['correct_slice']) if zh else 'New span → '+repr(e['correct_slice']), 'mono blue')
        c.text(20, 592, '·代表空格；标注单位是码点。' if zh else '· marks space; offsets count code points.', 'small'); y=641
    c.line(20, y-25, width-20, y-25)
    c.text(20, y, 'NFC片段，拼起来还需检查' if zh else 'NFC pieces need a boundary check', 'section')
    c.text(20, y+32, 'e + U+0301 → '+r['concatenation']['renormalized'], 'mono')
    c.text(20, y+61, '单独：NFC；拼接：不是NFC。' if zh else 'Each piece: NFC. Joined: not NFC.', 'small')
    if mobile:
        c.text(20, y+95, '合并会丢失区别；展开会移动标注。' if zh else 'Keys merge. Spans move.', 'small')
        c.text(20, y+125, '原文和变换政策分别保留。' if zh else 'Keep the original and the policy.', 'small')
    return c.finish()


renderers = {'nlp-overview': task_figure, 'linguistic-structure': structure_figure, 'text-normalization': normalization_figure}
for topic in TOPICS:
    data = compute(topic); folder = ROOT / 'public/examples/nlp' / topic; folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'data.json'
    if path.exists():
        if not equivalent(data, json.loads(path.read_text())): raise ValueError(f'Preserve changed numerical data: {path}')
    else: path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    for locale in ['zh', 'en']:
        for mobile in [False, True]:
            (folder / (locale+('-mobile' if mobile else '')+'.svg')).write_text(renderers[topic](data, locale=='zh', mobile))
    print(f'{topic}: four SVGs from {data["programSHA256"][:12]}')
