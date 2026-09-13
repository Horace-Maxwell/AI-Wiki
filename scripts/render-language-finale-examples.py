"""Compute three Chinese, evaluation and pragmatic figures from exact bilingual MDX programs.

Default: 011f drafts. --production requires actual production articles, with no
fallback. Numeric data is immutable; SVG redraws require fresh visual review.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,re,types
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('drawing',ROOT/'scripts/render-language-task-examples.py')
drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing)
TOPICS=('chinese-nlp','language-evaluation','computational-pragmatics')
BLUE=drawing.BLUE;TEAL=drawing.TEAL;ORANGE=drawing.ORANGE;GRAY=drawing.GRAY


def compute(topic,production=False):
    def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011f/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),metrics={},traces={},numbers={},
           scope='Original small computations from the current article program; no held-out corpus performance or paper reproduction.')
    r=d['result'];v=d['metrics'];numbers=d['numbers']
    if topic=='chinese-nlp':
        for kind in ('word','boundary'):v[kind+':f1']=r['scores'][kind]['f1']
        v['seeds']=r['coarse']['expected_selected'];v['coarse']=r['coarse']['expected_expanded'];v['fine']=r['fine']['expected_expanded']
        numbers['partial']=r['coarse']['expected_partial_words'];numbers['points']=r['code_points']['python_length'];numbers['utf16']=r['code_points']['utf16_units']
    elif topic=='language-evaluation':
        a=r['aggregation']
        for model in ('A','B'):
            for metric in ('macro','score'):v[model+':'+metric]=a[model][metric]
        for i,row in enumerate(r['settings']):v['setting:'+str(i)]=row['score']
        v['negation']=r['negation']['score']['score']
        from itertools import product
        d['resamples']=[]
        for indices in product(range(2),repeat=2):
            refs=[a['references'][i] for i in indices]
            scores=[m.corpus([a[key][i] for i in indices],refs,m.config(order=1,beta=1))['score'] for key in ('a','b')]
            delta=scores[0]-scores[1];d['resamples'].append(dict(indices=list(indices),delta=delta));numbers['delta:'+''.join(map(str,indices))]=delta
        numbers['observed']=r['paired']['observed'];numbers['mean']=r['paired']['mean'];numbers['positive']=r['paired']['positive_fraction']
    else:
        for layer in ('literal','listener'):
            for i in (0,1):v[layer+':'+str(i)]=r['base'][layer][0][i]
        for i,row in enumerate(r['cost_curve']):v['cost:'+str(i)]=row['probability']
        v['only_red']=r['only_red']['listener'][0][1];v['strong']=r['strong']['listener'][0][1]
        numbers['speaker_square']=r['base']['speaker'][0][0];numbers['speaker_circle']=r['base']['speaker'][0][1];numbers['evidence']=r['base']['evidence'][0]
    return drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
    titles={'chinese-nlp':('Words change the budget','词的粒度改变预算'),'language-evaluation':('Which system wins?','哪个系统领先？'),'computational-pragmatics':('Why did they say red?','为什么说红色的？')}
    c=drawing.Figure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;r=d['result'];v=d['metrics']
    def number(en,cn,key):c.para(t(en,cn)+f": {d['numbers'][key]:.6f}",'mono',f'data-number="{key}"')
    if topic=='chinese-nlp':
        c.para(t('Two invented annotation policies for the same seven-character text.','同一七字文本，两套虚构标注约定。'))
        c.para(r['text'],'mono','data-example="text"')
        for key,en,cn in [('coarse','Coarse','粗分'),('fine','Fine','细分')]:c.para(t(en,cn)+': '+' / '.join(r['policies'][key]),'small',f'data-policy="{key}"')
        c.heading('Words versus boundaries','词与边界，评分不同')
        c.metric(t('Word F1','词F1'),v['word:f1'],1,'word:f1');c.metric(t('Internal-boundary F1','内边界F1'),v['boundary:f1'],1,'boundary:f1',TEAL)
        c.para(t('Scale 0–1. Fine prediction, coarse reference. Matching one boundary does not match its adjacent words.','标尺0—1；细分预测对粗分参考。匹配一个边界不等于匹配两侧完整词。'))
        c.heading('One seed, different closure','同一种子，不同闭包')
        for key,en,cn in [('coarse','Coarse positions','粗分位置'),('fine','Fine positions','细分位置')]:c.para(t(en,cn)+': '+', '.join(map(str,r['single_seed'][key])),'mono',f'data-closure="{key}"')
        c.para(t('Seed position 3, counted from zero. Expand every word touched by that seed.','种子位置为3，从零计数；扩展其触及的整个词。'))
        c.heading('The budget grows','预算变大了')
        for key,en,cn in [('seeds','Character seeds','字符种子'),('coarse','After coarse closure','粗分闭包后'),('fine','After fine closure','细分闭包后')]:c.metric(t(en,cn),v[key],7,key,ORANGE if key=='coarse' else BLUE)
        c.para(t('Expected selected characters, scale 0–7. Each character is initially selected with probability 0.15.','期望选中字符数，标尺0—7；每字最初以0.15概率独立选择。'))
        number('Partly selected words','部分选择词期望','partial')
        c.para(t('Before closure, coarse policy. This is an expected count, not a probability or prediction accuracy.','闭包前、粗分约定；这是期望数量，不是概率或预测准确率。'))
        c.heading('Position units matter','位置单位不能混用')
        c.para(r['code_points']['text'],'mono','data-example="unicode"');number('Python code points','Python代码点','points');number('UTF-16 units','UTF-16编码单元','utf16')
        c.para(t('Character seeds followed by word closure; not ChineseBERT training or its masking sampler.','先抽字符种子再做词闭包；不是ChineseBERT训练或其遮盖采样器。'))
    elif topic=='language-evaluation':
        c.para(t('Invented references have lengths 10 and 2. Unigram F1, equal candidate/reference lengths.','虚构参考长度为10和2；一阶F1，每项输出与参考等长。'))
        c.heading('Mean versus pooled score','句平均与汇总分数')
        for metric,en,cn in [('macro','Sentence mean','句平均'),('score','Pooled counts','汇总计数')]:
            for model in ('A','B'):c.metric(t(en,cn)+' / '+model,v[model+':'+metric],1,model+':'+metric,BLUE if model=='A' else ORANGE)
        c.para(t('Scale 0–1. The ranking reverses because aggregation weights the items differently.','标尺0—1；汇总对样本赋权不同，排名因此反转。'))
        c.heading('Four paired resamples','四次配对重采样')
        for row in d['resamples']:
            key=''.join(map(str,row['indices']));number('Indices '+key,'索引'+key,'delta:'+key)
        number('Observed A minus B','原始A减B','observed');number('Resampling mean','重采样均值','mean');number('Positive fraction','正差比例','positive')
        c.para(t('Signed score differences. Same index sequence for both systems. The positive fraction is not a p-value.','有符号分数差；两系统使用同一索引序列，正差比例不是p值。'))
        c.heading('Settings change the number','配置改变数字')
        for i,en,cn in [(0,'Original case, no spaces','原大小写，去空白'),(1,'Casefold, no spaces','casefold，去空白'),(2,'Casefold, keep spaces','casefold，留空白')]:c.metric(t(en,cn),v['setting:'+str(i)],1,'setting:'+str(i),TEAL)
        c.para(t('A B versus ab; up to order 2, beta 2, scale 0–1. Effective-order and empty rules are stated in the program.','A B对ab；最高二阶、beta为2，标尺0—1。有效阶与空值规则见程序。'))
        c.heading('High overlap, reversed meaning','重合较高，含义却反转')
        for key in ('reference','candidate'):c.para(r['negation'][key],'small',f'data-negation="{key}"')
        c.metric(t('Character overlap score','字符重合分数'),v['negation'],1,'negation',ORANGE)
        c.para(t('Here: up to order 3, beta 2, scale 0–1. Deleting not keeps many fragments; this is not a human quality score.','此处最高三阶、beta为2，标尺0—1。删not仍保留许多片段；不是人工质量分。'))
    else:
        c.para(t('Invented objects: red square, red circle, blue circle. Available words: red, square, circle, blue.','虚构对象：红方块、红圆片、蓝圆片；备选话语：红、方、圆、蓝。'))
        c.heading('After hearing red','听到红色的之后')
        for layer,en,cn in [('literal','Literal','字面'),('listener','Pragmatic','语用')]:
            for i,label in [(0,t('red square','红方块')),(1,t('red circle','红圆片'))]:c.metric(t(en,cn)+' / '+label,v[layer+':'+str(i)],1,layer+':'+str(i),BLUE if layer=='literal' else TEAL)
        c.para(t('Scale 0–1; blue circle has zero support. Uniform priors, zero costs, alpha 1.','标尺0—1；蓝圆片支持为零。均匀先验、零成本、alpha为1。'))
        c.heading('Speaker choices are evidence','说话者选择提供证据')
        number('Red given red square','红方块时说红','speaker_square');number('Red given red circle','红圆片时说红','speaker_circle');number('Evidence for red','说红的边缘概率','evidence')
        c.heading('Cost can reverse the guess','代价可以反转判断')
        for i,row in enumerate(r['cost_curve']):c.metric(t('Square cost ','方的成本 ')+f"{row['cost']:g}",v['cost:'+str(i)],1,'cost:'+str(i),ORANGE)
        c.para(t('Bars: red-circle posterior after red, scale 0–1. Only the cost of square changes; higher cost makes avoiding it less informative.','条形：听到红后红圆片的后验，标尺0—1；只改变方的成本。成本变高，不说方提供的线索变弱。'))
        c.heading('Other assumptions change it','其他假设也会改变结果')
        c.metric(t('Only red available','只剩红可说'),v['only_red'],1,'only_red',GRAY);c.metric(t('Original words, alpha 5','原备选，alpha为5'),v['strong'],1,'strong',BLUE)
        c.para(t('Scale 0–1; red-circle posterior. The first case has only two red objects. This is a model of supplied meanings, not human-study data.','标尺0—1，红圆片后验；第一例只含两个红对象。语义是给定的，不是真人实验数据。'))
    c.para(t('Assumptions, derivations and exercises are in the article.','假设、推导与练习见正文。'))
    return c.finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--production',action='store_true');args=parser.parse_args()
    for topic in TOPICS:
        d=compute(topic,args.production);folder=ROOT/'public/examples/nlp'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            if not drawing.drawing.equivalent(d,json.loads(path.read_text())):raise ValueError('Preserve changed numeric data before regeneration: '+str(path))
        else:
            with path.open('x') as out:json.dump(d,out,ensure_ascii=False,indent=2,allow_nan=False);out.write('\n')
        for lang in ('en','zh'):
            for mobile in (False,True):(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
        print(topic+': four SVGs computed from current bilingual program')


if __name__=='__main__':main()
