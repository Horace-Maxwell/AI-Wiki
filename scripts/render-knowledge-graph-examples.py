"""Original 014e diagrams and charts computed from identical bilingual MDX.

Immutable output; production mode never falls back to drafts. No upstream assets.
"""
from pathlib import Path
import argparse
import hashlib
import html
import importlib.util
import json
import re
import types
import numpy as np

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('kg_drawing_base', R/'scripts/render-vector-index-examples.py')
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
audio, shared = base.audio, base.shared
bi, bars, plot, series = base.bi, base.bars, base.plot, base.series
BLUE, TEAL, ORANGE = base.BLUE, base.TEAL, base.ORANGE
TOPICS = ('knowledge-graphs', 'rdf-sparql', 'entity-linking', 'knowledge-graph-completion', 'transe', 'knowledge-graph-embeddings')


def compute(topic, production=False):
    if topic not in TOPICS:
        raise ValueError('Unknown topic')
    paths = [R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014e/{topic}/{lang}.mdx') for lang in ['en', 'zh']]
    blocks = [re.findall(r'```python\n(.*?)\n```', p.read_text(), re.S) for p in paths]
    if len(blocks[0]) != 1 or blocks[0] != blocks[1]:
        raise ValueError('One identical bilingual program required')
    code = blocks[0][0]+'\n'; module = types.ModuleType(topic)
    exec(compile(code, str(paths[0]), 'exec'), module.__dict__)
    result = json.loads(json.dumps(module.demo(), allow_nan=False))
    data = dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(), result=result,
                numbers={}, bars={}, plots={}, grids={}, flows={},
                scope='Original small graph/query/linking/protocol/training calculations, not public benchmark or production quality.')
    r, n, b, g, f = result, data['numbers'], data['bars'], data['grids'], data['flows']
    if topic == 'knowledge-graphs':
        f['evidence'] = [dict(label=bi('Person: Lin', '人员：Lin'), value=r['same_label_ids'][0]),
                         dict(label=bi('Laboratory', '实验室'), value=r['paths'][0]['via']),
                         dict(label=bi('City', '城市'), value=r['paths'][0]['end'])]
        n.update(input_rows=r['input_rows'], facts=r['distinct_facts'], assertions=r['distinct_assertions'], evidence_paths=len(r['paths']))
    elif topic == 'rdf-sparql':
        f['query'] = [dict(label=bi('Graph triples', '图三元组'), value=r['graph_size']),
                      dict(label=bi('Join solutions', '连接解'), value=r['joined_rows']),
                      dict(label=bi('Projected rows', '投影行'), value=r['projected_rows']),
                      dict(label=bi('DISTINCT rows', 'DISTINCT行'), value=r['distinct_rows'])]
        n['empty_pattern_rows'] = r['empty_pattern_rows']
    elif topic == 'entity-linking':
        ids = ['planet', 'metal', 'messenger']
        g['candidates'] = dict(values=[[dict(row['scores'])[e] for e in ids] for row in r['results'][:3]],
                               rows=[bi('Orbit', '轨道'), bi('Toxic', '有毒'), bi('Wings', '翅膀')],
                               columns=[bi('Planet', '行星'), bi('Metal', '金属'), bi('God', '信使')], domain=[0, 1])
        n['threshold'] = .35
    elif topic == 'knowledge-graph-completion':
        g['ranks'] = dict(values=[[a, b] for a, b in zip(r['raw_ranks'], r['filtered_ranks'])],
                          rows=[bi('Target e', '目标e'), bi('Target d', '目标d')],
                          columns=[bi('Raw', '原始'), bi('Filtered', '过滤')], domain=[0, 3])
        n.update(raw_mrr=r['raw_mrr'], filtered_mrr=r['filtered_mrr'], tie_average=r['all_tied_ranks']['realistic'])
    elif topic == 'transe':
        E, rel, _, pairs, _ = module.train_model(steps=0)
        steps = [0, 1, 10, 50, 100, 200, 400, 600]
        losses = [module.loss_grad(E, rel, pairs)[0]]
        for step in range(1, 601):
            _, dE, dR = module.loss_grad(E, rel, pairs)
            E = module.normalize(E-.2*dE); rel = rel-.2*dR
            if step in steps:
                losses.append(module.loss_grad(E, rel, pairs)[0])
        assert abs(losses[-1]-r['final_loss']) < 1e-12
        data['plots']['training'] = plot(steps, [series('hinge', losses, 'Mean training hinge', '训练平均合页损失', TEAL)], [0, 600, 0, .7], bi('Gradient steps', '梯度步数'), bi('Loss / margin 0.5', '损失 / 间隔0.5'))
        f['tails'] = [dict(label=bi('Tail 1', '尾实体1'), value='+1'), dict(label=bi('Translated head', '平移后的头'), value='0'), dict(label=bi('Tail 2', '尾实体2'), value='−1')]
        n.update(tail_gap=r['two_tail_gap'], error_sum=r['sum_translation_errors'], entity_min=min(r['entity_norms']), entity_max=max(r['entity_norms']))
    else:
        for model in ['distmult', 'complex']:
            values = iter(r[model]['scores'])
            g[model] = dict(values=[[None if i == j else next(values) for j in range(3)] for i in range(3)],
                            rows=[bi(x, x) for x in ['A', 'B', 'C']], columns=[bi(x, x) for x in ['A', 'B', 'C']], domain=[-5, 5])
        b['data_loss'] = bars([bi('DistMult', 'DistMult'), bi('ComplEx', 'ComplEx')],
                              [r[m]['data_loss'] for m in ['distmult', 'complex']], [0, .75], bi('Training logistic data loss', '训练逻辑数据损失'), [ORANGE, TEAL])
        n.update(distmult_parameters=r['distmult']['parameters'], complex_parameters=r['complex']['parameters'])
    return audio.drawing.drawing.clean(data)


def flow(c, key, rows, edges=None):
    """Vertical semantic steps; arrows express order/relations, not a metric axis."""
    lang = 'zh' if c.zh else 'en'
    x, width, height = 38, c.w-76, 53
    for i, row in enumerate(rows):
        y = c.y
        c.parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="8" fill="white" stroke="#b8c9e2" data-flow="{key}" data-step="{i}"/>')
        c.text(x+12, y+19, row['label'][lang], 'small', attrs=f'data-flow-label="{key}:{i}"')
        c.text(x+12, y+40, row['value'], 'mono', attrs=f'data-flow-value="{key}:{i}"')
        c.y += height
        if i < len(rows)-1:
            center = c.w/2
            y_start, y_end = (c.y+33, c.y+3) if key == 'tails' and i == 0 else (c.y+3, c.y+33)
            c.parts.append(f'<path d="M{center} {y_start} L{center} {y_end}" fill="none" stroke="{BLUE}" marker-end="url(#arrow)" data-flow-edge="{key}:{i}"/>')
            if edges:
                c.text(center+14, c.y+21, edges[i], 'small')
            c.y += 42
    c.y += 20


def matrix(c, key, record):
    """A labeled score table; no diagonal score is invented for unobserved pairs."""
    lang = 'zh' if c.zh else 'en'
    rows, columns = record['rows'], record['columns']
    left = 84.; width = c.w-left-20; cw = width/len(columns); ch = 44.; top = c.y+26
    lo, hi = record['domain']; scale = max(abs(lo), abs(hi))
    for j, label in enumerate(columns):
        c.text(left+(j+.5)*cw, top-10, label[lang], 'small', 'middle')
    for i, label in enumerate(rows):
        c.text(left-10, top+(i+.5)*ch+4, label[lang], 'small', 'end')
        for j, value in enumerate(record['values'][i]):
            x, y = left+j*cw, top+i*ch
            alpha = 0 if value is None else abs(value)/scale
            color = ORANGE if value is not None and value < 0 else BLUE
            tag = '' if value is None else f' data-value="{value}"'
            c.parts.append(f'<rect x="{x:.8f}" y="{y:.8f}" width="{cw:.8f}" height="{ch}" fill="{color}" fill-opacity="{alpha:.12f}" stroke="white" data-kg-cell="{key}:{i}:{j}" data-missing="{str(value is None).lower()}"{tag}/>')
            label = '—' if value is None else f'{value:.3g}'
            c.text(x+cw/2, y+ch/2+4, label, 'mono', 'middle', f'data-kg-cell-label="{key}:{i}:{j}" style="fill:{"white" if alpha>.6 else "#172b4d"}"')
    c.y = top+len(rows)*ch+26
    c.para(c.choose('Color scale: ', '颜色标尺：')+f'{lo:g} … {hi:g}')


TITLES = {
    'knowledge-graphs': ('Follow the evidence', '沿着证据查询'),
    'rdf-sparql': ('One graph, two witnesses', '一张图，两个匹配依据'),
    'entity-linking': ('Context changes the entity', '上下文改变实体选择'),
    'knowledge-graph-completion': ('Same scores, different ranks', '分数相同，排名改变'),
    'transe': ('Learn a shared translation', '学习共享平移'),
    'knowledge-graph-embeddings': ('Can the score tell direction?', '评分能区分方向吗？'),
}


def render(topic, d, zh, mobile):
    c = audio.AudioFigure(360 if mobile else 640, TITLES[topic][zh], zh)
    c.parts[1] = re.sub(r'<desc id="desc">.*?</desc>', '<desc id="desc">'+html.escape(c.choose('Original computations from the article program; synthetic data, not a public benchmark.', '正文程序的原创计算；使用合成数据，不是公共基准。'))+'</desc>', c.parts[1])
    t = c.choose; r = d['result']
    def number(key, en, cn):
        c.number(d, key, en, cn)
    if topic == 'knowledge-graphs':
        c.para(t('Same label: Lin. Different person IDs remain separate.', '名称都是Lin，人员ID仍分开。'))
        flow(c, 'evidence', d['flows']['evidence'], ['worksAt', 'locatedIn'])
        c.para(t('Another Lin: ', '另一个Lin：')+r['same_label_ids'][1])
        c.heading('Retain the source pairs', '保留来源配对')
        for i, row in enumerate(r['paths']):
            c.para(' + '.join(row['sources']), 'mono', f'data-evidence-path="{i}"')
        for key, en, cn in [('input_rows', 'Input rows', '输入行'), ('facts', 'Distinct facts', '不同事实'), ('assertions', 'Source assertions', '来源断言'), ('evidence_paths', 'Evidence paths', '证据路径')]:
            number(key, en, cn)
        c.para(t('Residence: unknown. A workplace path is not a home address.', '居住地：未知。工作地点路径不是住址。'), attrs='data-residence="'+r['residence']+'"')
    elif topic == 'rdf-sparql':
        c.para(t('Two people named Lin work in the same laboratory.', '两个叫Lin的人在同一实验室工作。'))
        flow(c, 'query', d['flows']['query'])
        c.heading('Equal value, different term', '同值，不同项')
        c.para('"1" ≠ "01"', 'mono')
        c.para(t('Integer values are both 1; lexical forms differ.', '整数值都是1，词法形式不同。'))
        c.para(t('Blank label b0 in two files: separate scopes.', '两份文件中的b0：各有作用域。'))
        number('empty_pattern_rows', 'Empty-pattern solutions', '空模式解数')
    elif topic == 'entity-linking':
        c.para(t('One mention: Mercury. Three different contexts.', '同一提及Mercury，三个不同上下文。'))
        c.heading('Candidate scores', '候选得分')
        matrix(c, 'candidates', d['grids']['candidates'])
        c.para(t('0.85 × cosine + 0.15 × alias share', '0.85 × 余弦 + 0.15 × 别名占比'))
        c.heading('When evidence is missing', '缺少证据时')
        for key, en, cn, value in [('context', 'Unknown words: abstain', '未知词：拒绝决策', r['results'][3]['reason']), ('alias', 'No alias: no candidate', '无别名：无候选', r['missing_alias'][1]), ('gold', 'Metal omitted: cannot choose it', '金属漏召回：无法选中', r['removed_gold'][1])]:
            c.para(t(en, cn), attrs=f'data-decision="{key}" data-reason="{value}"')
        number('threshold', 'Absolute score threshold', '绝对分数阈值')
        c.para(t('Scores are not calibrated probabilities.', '分数不是校准概率。'))
    elif topic == 'knowledge-graph-completion':
        c.para(t('Both d and e are known positive answers.', 'd和e都是已知正例答案。'))
        c.heading('Lower rank is earlier', '排名越小越靠前')
        matrix(c, 'ranks', d['grids']['ranks'])
        c.para(t('Unchanged scores: ', '未改变的分数：')+f'd={r["scores"]["d"]}, e={r["scores"]["e"]}')
        number('raw_mrr', 'Raw MRR', '原始MRR'); number('filtered_mrr', 'Filtered MRR', '过滤MRR')
        c.heading('Six tied candidates', '六个候选同分')
        c.para(t('Optimistic 1; pessimistic 6.', '乐观排名1，悲观排名6。'))
        number('tie_average', 'Average-position rank', '平均位置排名')
        c.para(t('Known positives filter evaluation; they do not construct scores.', '已知正例只过滤评估，不构造评分。'))
    elif topic == 'transe':
        c.para(t('Three positive pairs; 30 corruption pairs; dimension 8.', '三个正配对，30个损坏配对，维度8。'))
        c.heading('Fit the training pairs', '拟合训练配对')
        c.chart('training', d['plots']['training'])
        number('entity_min', 'Minimum entity norm', '最小实体范数'); number('entity_max', 'Maximum entity norm', '最大实体范数')
        c.heading('Two tails around one point', '一个点两侧的尾实体')
        c.para(t('Separate geometry example: vertical coordinates, common x=1.', '独立几何例：下方为纵坐标，共同横坐标x=1。'))
        flow(c, 'tails', d['flows']['tails'])
        number('tail_gap', 'Tail separation', '尾实体间距'); number('error_sum', 'Sum of translation errors', '平移误差之和')
        c.para(t('Training fit only; no held-out result.', '仅训练拟合，没有留出成绩。'))
    else:
        c.para(t('Rows are heads; columns are tails. Six trained labels.', '行为头，列为尾；六个训练标签。'))
        for model, title in [('distmult', 'DistMult'), ('complex', 'ComplEx')]:
            c.heading(title, title); matrix(c, model, d['grids'][model])
        c.para(t('Blue positive; orange negative; — means not evaluated.', '蓝为正，橙为负；—表示未评估。'))
        c.heading('Symmetric loss cannot beat ln 2', '对称损失无法低于ln 2')
        shared.draw_bars(c, 'data_loss', d['bars']['data_loss'])
        number('distmult_parameters', 'DistMult real parameters', 'DistMult实参数'); number('complex_parameters', 'ComplEx real parameters', 'ComplEx实参数')
        c.para(t('Different parameter counts; this is a structural training example.', '参数数目不同；这是结构性训练例子。'))
    return c.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--production', action='store_true'); args = parser.parse_args()
    outputs = {}
    for topic in TOPICS:
        data = compute(topic, args.production); folder = R/'public/examples/generative'/topic
        outputs[folder/'data.json'] = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n'
        for lang in ['en', 'zh']:
            for mobile in [False, True]:
                outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')] = render(topic, data, lang == 'zh', mobile)
    for path, text in outputs.items():
        if path.exists() and path.read_text() != text:
            raise ValueError('Preserve and review earlier output: '+str(path))
    for path, text in outputs.items():
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('x') as f: f.write(text)
    print('Six computed diagrams; 24 bilingual responsive SVG variants.')


if __name__ == '__main__':
    main()
