"""Compute four dialogue and transfer figures from exact bilingual MDX programs.

Default: 011e drafts. --production requires actual production articles, with no
fallback. Numeric data is immutable; SVG redraws require fresh visual review.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,re,types
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('drawing',ROOT/'scripts/render-language-task-examples.py')
drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing)
TOPICS=('dialogue-systems','semantic-parsing','multilingual-nlp','low-resource-languages')
BLUE=drawing.BLUE;TEAL=drawing.TEAL;ORANGE=drawing.ORANGE;GRAY=drawing.GRAY


def compute(topic,production=False):
    def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011e/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),metrics={},traces={},numbers={},
           scope='Original small computations from the current article program; no held-out corpus performance or paper reproduction.')
    r=d['result'];v=d['metrics']
    if topic=='dialogue-systems':
        d['traces']['north_belief']=[r['initial'][0]]+[row['posterior'][0] for row in r['trace']]
        for key,value in r['one_query']['action_values'].items():d['numbers']['half:'+key]=value
        for key in ('offer:0','ask'):d['numbers']['north:'+key]=r['after_north']['action_values'][key]
        v['joint']=r['metrics']['joint_goal_accuracy'];v['slot']=r['metrics']['slot_accuracy']
    elif topic=='semantic-parsing':
        for i,value in enumerate(r['initial_on_a']['probabilities']):v[f'initial:{i}']=value
        d['numbers']['world_a_loss']=r['initial_training_loss']
        d['traces']['both_worlds_loss']=r['training_loss']
        for row in r['marginal_vs_program']['answer_distribution']:v[f'answer:{row["answer"]}']=row['probability']
    elif topic=='multilingual-nlp':
        v['raw']=r['raw_heldout_accuracy'];v['aligned']=r['aligned']['accuracy']
        d['numbers']['rank']=r['nonidentifiable']['rank'];d['numbers']['distorted_error']=r['distorted_seed_squared_error']
        for i,row in enumerate(r['sampling']):v[f'sampling:{i}']=row['probabilities'][1]
        for key in ('micro','macro'):v[key]=r['aggregation'][key]
    else:
        for method in ('scratch','transfer'):
            for metric in ('micro','macro'):v[method+':'+metric]=r[method][1]['mean'][metric]
        for i,row in enumerate(r['rare_bright_posteriors']):
            v[f'posterior:{i}']=row['mean'];d['numbers'][f'variance:{i}']=row['variance']
        pool,test=m.invented_data();d['strong_prior']=m.evaluate(m.fit(pool,r['prior'],4),test)
        d['numbers']['strong_common']=d['strong_prior']['per_group']['common']['accuracy']
        d['numbers']['strong_rare']=d['strong_prior']['per_group']['rare']['accuracy']
    return drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
    titles={'dialogue-systems':('Ask, offer or hand off','追问、提交，还是转人工'),
            'semantic-parsing':('Right answer, wrong rule','答案正确，规则却可能错'),
            'multilingual-nlp':('A fit is not a unique map','拟合成功，不等于映射唯一'),
            'low-resource-languages':('Who gains from transfer?','迁移究竟帮助了谁？')}
    c=drawing.Figure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;r=d['result'];v=d['metrics']
    def number(en,cn,key):c.para(t(en,cn)+f": {d['numbers'][key]:.6f}",'mono',f'data-number="{key}"')
    if topic=='dialogue-systems':
        c.para(t('Two static goals. Observations are supplied; this is not speech recognition.','两个静态目标；观察已给定，不是语音识别。'))
        c.heading('Belief changes with evidence','信念随证据变化')
        values=d['traces']['north_belief'];c.trace(values,c.y,1,'north_belief');c.y+=155
        c.para(t('North probability, scale 0–1. Horizontal axis: supplied observations, starting at prior 0.','北目标概率，标尺0—1；横轴为给定观察次数，从先验0开始。'))
        c.para(t('Signals: north, south, north. Given the goal, observations are assumed independent.','观察依次为北、南、北；假设给定目标后观察独立。'))
        c.heading('At equal belief','两个目标各信一半')
        for key,en,cn in [('handoff','Hand off','转人工'),('offer:0','Offer north','提交北'),('offer:1','Offer south','提交南'),('ask','Ask once','追问一次')]:number(en,cn,'half:'+key)
        c.para(t('Signed utility units, not probabilities. Correct offer +1; wrong offer −3; handoff −0.2; asking costs 0.1.','有正负的效用单位，不是概率。提交正确+1、错误−3，转人工−0.2，追问成本0.1。'))
        c.heading('One more question at 90%','已经九成把握，还要问吗？')
        number('Offer north','直接提交北','north:offer:0');number('Ask, then choose','追问后再选择','north:ask')
        c.para(t('After a conflicting reply, handoff is still available. Its inclusion raises the query value to 0.644.','冲突回答后仍可转人工；纳入这个选项，追问价值为0.644。'))
        c.heading('State metrics are different','两种状态指标不同')
        c.metric(t('Per-slot accuracy','逐槽准确率'),v['slot'],1,'slot',BLUE);c.metric(t('Joint state accuracy','联合状态准确率'),v['joint'],1,'joint',ORANGE)
        c.para(t('Scale 0–1. Three turns, two slots, one wrong slot each turn. Neither is task completion.','标尺0—1；三回合、两槽，每回合错一槽。两项都不等于任务完成。'))
    elif topic=='semantic-parsing':
        c.para(t('Controlled query: how many light objects? The intended sense is low weight.','受控查询：多少light物体？预期词义为重量轻。'))
        c.heading('World A cannot choose a rule','世界A无法识别规则')
        for i,label in enumerate([t('Weight is light','重量轻'),t('Color is pale','颜色浅'),t('Always return 2','恒定返回2')]):c.metric(label,v[f'initial:{i}'],1,f'initial:{i}',ORANGE if i==2 else BLUE)
        c.para(t('Initial program probabilities, scale 0–1. All three return 2 in A.','初始程序概率，标尺0—1；三个程序在A中都返回2。'))
        number('Answer loss on A','A上的答案损失','world_a_loss')
        c.para(t('Zero loss does not identify the intended program. The preferred constant fails when B has one light object.','零损失未识别预期程序；B只有一个轻物体时，偏好的常数会答错。'))
        c.heading('Add a distinguishing world','加入能区分的世界')
        trace=d['traces']['both_worlds_loss'];c.para(f'{trace[0]:.6f} → {trace[-1]:.6f}','mono');c.trace(trace,c.y,1.3,'both_worlds_loss');c.y+=155
        c.para(t('Mean answer loss, scale 0–1.3; horizontal axis: updates. A and B are now both training data.','平均答案损失，标尺0—1.3；横轴为更新次数。A与B此时都是训练数据。'))
        c.heading('Program versus answer','最佳程序，还是最佳答案')
        c.para(t('Separate weights: programs have probabilities [3/7,2/7,2/7] and answers [1,2,2].','另设权重：程序概率[3/7,2/7,2/7]，答案[1,2,2]。'))
        for value in (1,2):c.metric(t(f'Combined answer {value}',f'汇总答案{value}'),v[f'answer:{value}'],1,f'answer:{value}',BLUE if value==1 else ORANGE)
        c.para(t('Scale 0–1. Best program answers 1; combined answer mass favors 2.','标尺0—1；最佳程序答1，汇总答案概率却偏向2。'))
    elif topic=='multilingual-nlp':
        c.para(t('Six invented vector pairs, related by a known rotation; three seed pairs and three held-out labels.','六对虚构向量由已知旋转连接；三对种子，三对留出标签。'))
        c.heading('Held-out label accuracy','留出标签准确率')
        c.metric(t('Original coordinates','原坐标'),v['raw'],1,'raw',GRAY);c.metric(t('After orthogonal mapping','正交映射后'),v['aligned'],1,'aligned')
        c.para(t('Scale 0–1. Target vectors remain available. This constructed geometry is not a language benchmark.','标尺0—1，目标向量仍可见；构造几何不是语言基准。'))
        c.heading('One seed, two answers','一个种子，两种答案')
        c.para('[1,0] → [1,0]','mono');number('Cross-product rank','交叉矩阵秩','rank')
        c.para(t('Identity: [0,1] → [0,1]','单位映射：[0,1] → [0,1]'),'mono','data-map="identity"')
        c.para(t('Reflection: [0,1] → [0,−1]','反射：[0,1] → [0,−1]'),'mono','data-map="reflection"')
        c.para(t('Both maps fit the seed exactly. A sheared target space instead leaves positive fitting error:','两个映射都精确拟合种子；另一个剪切目标空间则留下正拟合误差：'))
        number('Sheared seed error','剪切种子误差','distorted_error')
        c.heading('Who gets training exposure?','谁获得训练曝光？')
        c.para(t('Independent mixture example: corpus sizes [10000,100]. Bars show the smaller corpus probability.','独立混合例子：语料规模[10000,100]；条形为小语料采样概率。'))
        for i,row in enumerate(r['sampling']):c.metric(f'alpha = {row["alpha"]:.1f}',v[f'sampling:{i}'],1,f'sampling:{i}',TEAL)
        c.para(t('Scale 0–1. Repeating examples does not create independent data.','标尺0—1；重复样本不会创造独立数据。'))
        c.heading('Keep languages visible','别把语言藏进平均数')
        for key,en,cn in [('micro','Micro accuracy','微平均准确率'),('macro','Macro accuracy','宏平均准确率')]:c.metric(t(en,cn),v[key],1,key,BLUE if key=='micro' else ORANGE)
        c.para(t('Separate scores 90/100 and 1/10; scale 0–1. Different language weights explain the gap.','独立分数90/100与1/10，标尺0—1；语言权重不同导致差距。'))
    else:
        c.para(t('Invented common and rare groups reverse cue meanings. Labels and source priors are supplied.','虚构common与rare群体反转线索含义；标签与源先验已给定。'))
        c.heading('Only one target annotation','只有一条目标标注')
        for method,en,cn in [('scratch','Scratch','从头学习'),('transfer','Transfer','迁移')]:
            for metric,metric_en,metric_cn in [('micro','micro','微平均'),('macro','macro','宏平均')]:c.metric(t(en+' / '+metric_en,cn+' / '+metric_cn),v[method+':'+metric],1,method+':'+metric,BLUE if method=='scratch' else ORANGE)
        c.para(t('Expected accuracy over all 12 one-label choices, scale 0–1. Transfer raises the pooled score but lowers the equal-group score.','对12种单标签选择取期望，标尺0—1。迁移提高总体分数，却降低等权群体分数。'))
        c.heading('A wrong prior resists labels','错误先验会抵抗标签')
        for i in range(3):c.metric(t(f'{i} negative labels',f'{i}个负标签'),v[f'posterior:{i}'],1,f'posterior:{i}',TEAL)
        c.para(t('Rare bright cue: posterior mean, scale 0–1. Predict class 1 only above 0.5. Prior strength is 2.','rare的bright线索：后验均值，标尺0—1；超过0.5才判1。先验强度为2。'))
        for i in range(3):number(f'Variance after {i}',f'{i}标签后方差',f'variance:{i}')
        c.para(t('Unexpected evidence can first increase posterior variance. These are model quantities, not calibration guarantees.','意外证据可以先增加后验方差；这些是模型量，不保证经验校准。'))
        c.heading('Stronger is not always better','先验更强，不一定更好')
        number('Common accuracy','common准确率','strong_common');number('Rare accuracy','rare准确率','strong_rare')
        c.para(t('Separate run: all 12 labels, wrong prior strength 4. Two negative labels per rare cue are still insufficient.','独立运行：全部12标签、错误先验强度4；每种rare线索的两个相反标签仍不够。'))
        c.para(t('The fixed test has 8 common and 2 rare items. Subset variation is not a real-language confidence interval.','固定测试含8个common、2个rare样本；子集变化不是真实语言置信区间。'))
    c.para(t('See the article for assumptions and independent checks.','假设与独立检查见正文。'))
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
