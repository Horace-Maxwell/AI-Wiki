"""Compute two original retrieval-evaluation illustrations from actual MDX."""
from pathlib import Path
import argparse
import hashlib
import html
import importlib.util
import json
import re
import types

R = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('retrieval_drawing_base', R/'scripts/render-knowledge-graph-examples.py')
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
audio, shared, bi, bars = base.audio, base.shared, base.bi, base.bars
BLUE, TEAL, ORANGE = base.BLUE, base.TEAL, base.ORANGE
TOPICS = ('retrieval-metrics', 'search-relevance-judgments')


def compute(topic, production=False):
    if topic not in TOPICS: raise ValueError('Unknown topic')
    paths = [R/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-014/drafts-014f/{topic}/{lang}.mdx') for lang in ['en','zh']]
    blocks = [re.findall(r'```python\n(.*?)\n```', p.read_text(), re.S) for p in paths]
    if len(blocks[0]) != 1 or blocks[0] != blocks[1]: raise ValueError('Require one identical bilingual program')
    code = blocks[0][0]+'\n'; module = types.ModuleType(topic)
    exec(compile(code, str(paths[0]), 'exec'), module.__dict__)
    r = json.loads(json.dumps(module.demo(), allow_nan=False))
    d = dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(), result=r, numbers={}, bars={}, plots={}, grids={},
             scope='Original synthetic arithmetic and missing-judgment counterexample, not empirical benchmark results.')
    if topic == 'retrieval-metrics':
        a = r['query_a']
        d['bars']['metrics'] = bars([bi('P@2','P@2'),bi('Recall@2','Recall@2'),bi('AP / all ranks','AP / 全排序'),bi('RR / all ranks','RR / 全排序')],
                                   [a[k] for k in ['precision','recall','ap','rr']], [0,1], bi('Score, declared denominators','得分，分母各有含义'),[BLUE,BLUE,TEAL,TEAL])
        d['bars']['gain'] = bars([bi('Exponential','指数增益'),bi('Linear','线性增益')],
                                [r[k]['ndcg'] for k in ['reversed_exponential','reversed_linear']], [0,1], bi('nDCG@2 / log2(rank+1)','nDCG@2 / log2(rank+1)'), [ORANGE,BLUE])
        d['numbers'].update(macro_recall=r['aggregate']['macro_recall'], micro_recall=r['aggregate']['micro_recall'], map=r['aggregate']['map'])
    else:
        columns=['a','b','c','e','f']
        d['grids']['judgments']=dict(values=[[r['pools'][p].get(x) for x in columns] for p in ['deeper','expanded']],
                                    rows=[bi('A/B','A/B'),bi('A/B/C','A/B/C')],columns=[bi(x,x) for x in columns],domain=[0,2])
        d['bars']['policies']=bars([bi('Unknown = 0','未知计零'),bi('Condensed','压缩排序'),bi('Expanded pool','补充判断')],
                                  [r[k]['precision'] for k in ['newcomer_zero','newcomer_condensed','newcomer_expanded']], [0,1], bi('P@2, unchanged input run','P@2，原始排序未变'), [ORANGE,BLUE,TEAL])
        d['numbers'].update(before=r['newcomer_zero']['judged_fraction'], after=r['newcomer_expanded']['judged_fraction'], agreement=r['agreement']['exact'])
    return audio.drawing.drawing.clean(d)


def render(topic, d, zh, mobile):
    title = ('One ranking, many scores','一份排序，几种问题') if topic=='retrieval-metrics' else ('Unknown is not grade zero','未知不是等级零')
    c=audio.AudioFigure(360 if mobile else 640,title[zh],zh); t=c.choose
    desc=t('Original computed retrieval examples with synthetic judgments and explicit policies.','原创检索计算，采用合成判断和明确计分协议。')
    c.parts[1]=re.sub(r'<desc id="desc">.*?</desc>','<desc id="desc">'+html.escape(desc)+'</desc>',c.parts[1])
    if topic=='retrieval-metrics':
        c.para(t('Run: a → u → b → c','排序：a → u → b → c'),'mono')
        c.para(t('Grades: 3, unknown, 1, 0. Unknown scores zero.','等级：3、未知、1、0。未知按零计分。'))
        c.heading('What does each score count?','每个分数在计算什么？')
        shared.draw_bars(c,'metrics',d['bars']['metrics'])
        c.para(t('AP divides by both known positives. RR stops at the first hit.','AP分母含两个已知正例；RR只看首次命中。'))
        c.heading('Now reverse the two positives','再把两个正例交换位置')
        c.para(t('Fixed run: b → a. Only the gain changes.','固定排序：b → a。只改变增益。'),'mono')
        shared.draw_bars(c,'gain',d['bars']['gain'])
        c.heading('Add query B: one hit out of five','加入查询B：五个正例找到一个')
        c.number(d,'macro_recall','Macro recall@2','宏平均召回@2')
        c.number(d,'micro_recall','Micro recall@2','微平均召回@2')
        c.number(d,'map','MAP / two queries','MAP / 两查询')
        c.para(t('Synthetic arithmetic, not a retrieval benchmark.','合成数据计算，不是检索基准成绩。'))
    else:
        c.para(t('New run C: e → f → a → c','新排序C：e → f → a → c'),'mono')
        c.heading('Judgments from depth-2 pools','深度2候选池取得的判断')
        base.matrix(c,'judgments',d['grids']['judgments'])
        c.para(t('— means unjudged; 0 is an assessed negative.','—表示未标注；0是已判断的不相关。'))
        c.heading('Three policies, three answers','三种处理，三个答案')
        shared.draw_bars(c,'policies',d['bars']['policies'])
        for key, label in [('newcomer_zero',t('Unknown = 0: ','未知计零：')),('newcomer_condensed',t('Condensed: ','压缩排序：')),('newcomer_expanded',t('Expanded: ','补充判断：'))]:
            c.para(label+' → '.join(d['result'][key]['selected']), 'mono', attrs=f'data-selected="{key}"')
        c.para(t('Condensing changes evaluated positions.','压缩改变了计分位置。'))
        c.para(t('It does not recover the complete-label score here.','本例仍不同于完整标签分数。'))
        c.heading('Original top-two judged fraction','原始前两位的标注比例')
        c.number(d,'before','Before expansion','扩充之前');c.number(d,'after','After expansion','扩充之后')
        c.number(d,'agreement','Exact agreement / 3 pairs','等级一致率 / 3对判断')
        c.para(t('All documents and labels are authored examples.','所有文档和标签均为编写的示例。'))
    return c.finish()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--production',action='store_true');a=p.parse_args();outputs={}
    for topic in TOPICS:
        d=compute(topic,a.production);folder=R/'public/examples/generative'/topic
        outputs[folder/'data.json']=json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
        for lang in ['en','zh']:
            for mobile in [False,True]:outputs[folder/(lang+('-mobile' if mobile else '')+'.svg')]=render(topic,d,lang=='zh',mobile)
    for path,text in outputs.items():
        if path.exists() and path.read_text()!=text:raise ValueError('Preserve previous output: '+str(path))
    for path,text in outputs.items():
        if not path.exists():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('x') as f:f.write(text)
    print('Two computed figures, eight bilingual responsive SVG variants.')


if __name__=='__main__':main()
