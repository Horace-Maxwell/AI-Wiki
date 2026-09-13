"""Compute four sequence-learning figures from exact bilingual MDX programs.

Default: 011c drafts. --production requires actual production articles, with no
fallback. Numeric data is immutable; SVG redraws require fresh visual review.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,re,types
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('drawing',ROOT/'scripts/render-language-task-examples.py')
drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing)
TOPICS=('machine-translation','seq2seq','teacher-forcing','exposure-bias')
BLUE=drawing.BLUE;TEAL=drawing.TEAL;ORANGE=drawing.ORANGE;GRAY=drawing.GRAY


def compute(topic,production=False):
    def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011c/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),metrics={},traces={},
           scope='Original small computations from the current article program; no held-out corpus performance or paper reproduction.')
    r=d['result'];v=d['metrics']
    if topic=='machine-translation':
        for i,p in enumerate(r['hand_responsibilities'][0]):v[f'hand:{i}']=p
        d['handUpdate']=m.fit([([1,1],[0,1])],[[.5,.5],[.8,.2],[.1,.9]],steps=1)[0].tolist()
        v['null_after']=d['handUpdate'][0][0];v['word_after']=d['handUpdate'][1][0]
        for i,lp in enumerate(r['output_order_log_probabilities']):v[f'order:{i}']=math.exp(lp)
        d['traces']['training_negative_log_likelihood']=[-x for x in r['log_likelihood']]
    elif topic=='seq2seq':
        v.update(initial_nll=r['initial_token_nll'],final_nll=r['final_token_nll'],training_exact=r['training_exact_matches']/r['training_pairs'])
        d['shownPredictions']=[next(row for row in r['predictions'] if row['source']==source) for source in ([],[0,1],[0,1,1])]
    elif topic=='teacher-forcing':
        v.update(initial_nll=r['initial_token_nll'],final_nll=r['final_token_nll'],gradient_difference=r['full_vs_detached_embedding_gradient_l2'])
        p=m.initialize();short=m.pack([[0,1],[]]);padded=m.pack([[0,1],[]],pad_to=8)
        d['paddingExample']={'inputs':short[0].tolist(),'targets':short[1].tolist(),'mask':short[2].astype(int).tolist(),
                             'validTokens':int(short[2].sum()),'paddedWidth':8}
        v['short_loss']=m.loss_grad(p,*short)[0];v['padded_loss']=m.loss_grad(p,*padded)[0]
    else:
        for key,result in [('no_recovery','no_recovery'),('recovery','recovery_point_four'),('periodic','periodic_boundary')]:d['traces'][key]=r[result]
        for i,row in enumerate(r['schedules']):
            value=row['gold_second_token_nll'];v[f'gold_nll:{i}']=0.0 if value==0 else value
        v['data_error']=r['diagnostic']['data_error'];v['model_error']=r['diagnostic']['model_error']
    return drawing.drawing.clean(d)


def tokens(values,empty='∅'):
    return ' '.join({2:'EOS',3:'BOS',4:'PAD',-1:'—'}.get(x,str(x)) for x in values) or empty


def render(topic,d,zh,mobile):
    titles={'machine-translation':('Words without word order','词能对上，顺序仍缺失'),
            'seq2seq':('Read, write, then stop','先读取，再生成，最后停止'),
            'teacher-forcing':('Shift inputs, keep gradients','输入要移位，梯度仍回传'),
            'exposure-bias':('Errors can accumulate or fade','偏离可能累积，也可能恢复')}
    c=drawing.Figure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;r=d['result'];v=d['metrics']
    if topic=='machine-translation':
        c.para(t('Model 1 lexical component. Output length is given; this is not a full translator.','Model 1词汇组件；输出长度已给定，不是完整翻译器。'))
        c.heading('Repeated source positions','重复词仍是多个源位置')
        c.para('source=[1,1]; target=[0,1]','mono')
        c.para(t('For target word 0; responsibilities sum to 1.','针对目标词0；三个责任之和为1。'))
        for i,label in enumerate([t('NULL: 5/21','NULL：5/21'),t('Position 1: 8/21','位置1：8/21'),t('Position 2: 8/21','位置2：8/21')]):c.metric(label,v[f'hand:{i}'],1,f'hand:{i}',GRAY if i==0 else BLUE)
        c.heading('One hand-case EM update','手算例子的一次EM更新')
        c.metric(t('NULL → word 0: 3/10','NULL → 词0：3/10'),v['null_after'],1,'null_after',GRAY)
        c.metric(t('Source 1 → word 0: 12/19','源1 → 词0：12/19'),v['word_after'],1,'word_after')
        c.para(t('Bars use 0–1 probability. Each unshown word 1 probability is the row complement.','以上条形使用0—1概率标尺；未展示的词1概率是各行的补数。'))
        c.heading('Five invented training pairs','五对虚构训练样本')
        trace=d['traces']['training_negative_log_likelihood'];c.para(t('Negative log likelihood, summed over tokens.','负对数似然，按词元求和。'))
        c.para(f'{trace[0]:.6f} → {trace[-1]:.6f}','mono');c.trace(trace,c.y,8,'training_negative_log_likelihood');c.y+=155
        c.para(t('Horizontal axis: EM updates, including initial 0.','横轴为EM更新次数，包括初始0。'))
        c.heading('Swap the output word order','交换输出词序仍同分')
        for i,label in enumerate(['[0,1]','[1,0]']):c.metric(label,v[f'order:{i}'],1,f'order:{i}',TEAL)
        c.para(t('Given source [1,2], after training; probabilities at fixed length 2, scale 0–1.','给定源[1,2]，训练后、固定长度2的输出概率；标尺0—1。'))
    elif topic=='seq2seq':
        c.para(t('Reverse binary strings of length 0–3. All 15 examples are training data.','反转长度0—3的二元串；15条全部是训练数据。'))
        c.heading('Training loss endpoints','训练损失的两个端点')
        for key,label in [('initial_nll',t('Initial token NLL','初始词元NLL')),('final_nll',t('After 700 updates','700次更新后'))]:c.metric(label,v[key],1.2,key,GRAY if key=='initial_nll' else BLUE)
        c.para(t('NLL scale 0–1.2; includes EOS. No intermediate trajectory is inferred.','NLL标尺0—1.2，包含EOS；没有推测中间轨迹。'))
        c.metric(t('Training exact matches: 15/15','训练精确匹配：15/15'),v['training_exact'],1,'training_exact',TEAL)
        c.para(t('Fraction scale 0–1. Includes correct termination; not held-out accuracy.','比例标尺0—1，包括正确终止；不是留出准确率。'))
        c.heading('Three observed predictions','三个实际训练集预测')
        for i,row in enumerate(d['shownPredictions']):
            c.para(t('Source: ','源：')+tokens(row['source']),'mono',f'data-source="{i}"')
            c.para(t('Gold: ','目标：')+tokens(row['target']+[2]),'mono',f'data-gold="{i}"')
            c.para(t('Greedy: ','贪心：')+tokens(row['greedy']['tokens']),'mono',f'data-greedy="{i}"')
            c.para(t('Terminated: ','已终止：')+str(row['greedy']['terminated']).lower(),'mono',f'data-terminated="{i}"')
            c.para(t('Log probability: ','对数概率：')+f'{row["greedy"]["log_probability"]:.6f}','mono')
        c.heading('A cap does not emit EOS','上限不等于模型输出EOS')
        c.para(t('An unfinished prefix keeps terminated=false. Length 4 remains an exercise, not a measured result.','未完成前缀保留terminated=false；长度4仍是练习，不是已测结果。'))
    elif topic=='teacher-forcing':
        c.para(t('True earlier symbols are inputs. The current target is never its own input.','输入是较早的真实符号，不能提前提供当前目标。'))
        c.heading('Shift and mask: two examples','移位与掩码：两条样本')
        a=d['paddingExample']
        for i in range(2):
            for key,en,cn in [('inputs','Input: ','输入：'),('targets','Target: ','目标：'),('mask','Mask: ','掩码：')]:
                value=' '.join(map(str,a[key][i])) if key=='mask' else tokens(a[key][i])
                c.para(t(en,cn)+value,'mono',f'data-padding="{key}:{i}"')
        c.para(t('Four valid targets include two EOS tokens. PAD contributes no loss or gradient.','四个有效目标包含两个EOS；PAD不贡献损失或梯度。'))
        for key,label in [('short_loss',t('Width 3: token NLL','宽度3：词元NLL')),('padded_loss',t('Width 8: same token NLL','宽度8：同一词元NLL'))]:c.metric(label,v[key],1.2,key,TEAL)
        c.para(t('Same parameters, same examples, scale 0–1.2.','同参数、同样本，标尺0—1.2。'))
        c.heading('Training on two other strings','另外两条序列的训练')
        c.para('0 1 0 / 1 0 1','mono')
        for key,label in [('initial_nll',t('Initial token NLL','初始词元NLL')),('final_nll',t('After 400 updates','400次更新后'))]:c.metric(label,v[key],1.2,key,GRAY if key=='initial_nll' else BLUE)
        c.para(t('NLL scale 0–1.2; eight valid targets.','NLL标尺0—1.2；八个有效目标。'))
        c.heading('Same forward pass, new gradient','前向相同，梯度却不同')
        c.metric(t('Embedding gradient L2 gap','嵌入梯度L2差'),v['gradient_difference'],.03,'gradient_difference',ORANGE)
        c.para(t('Scale0–0.03. Full BPTT versus intentionally detached history, at initialization. Teacher forcing does not require detachment.','标尺0—0.03；初始化时比较完整BPTT与故意截断历史。教师强制不要求截断。'))
    else:
        c.para(t('Two states describe current context deviation, not whether history ever contained an error.','两态描述当前上下文偏离，不是历史上是否曾出错。'))
        for key,en,cn in [('no_recovery','No recovery: rho=0','不恢复：rho=0'),('recovery','Recovery: rho=0.4','可恢复：rho=0.4'),('periodic','Boundary: epsilon=rho=1','边界：epsilon=rho=1')]:
            c.heading(en,cn);trace=d['traces'][key]
            c.para(t('Deviation probability, scale 0–1.','偏离概率，标尺0—1。'))
            c.trace(trace,c.y,1,key);c.y+=155
            c.para(t('Horizontal axis: steps; e0=0.','横轴为步数，e0=0。'))
            if key!='periodic':c.para(f'epsilon=0.1; e20={trace[-1]:.6f}','mono')
        c.heading('Changing the training target','前缀替换改变拟合目标')
        c.para(t('Fair data: x2=x1. Independent sampled prefix with probability r; original label stays fixed.','公平数据x2=x1；以概率r使用独立采样前缀，原标签不变。'))
        for i,row in enumerate(r['schedules']):c.metric(f'r={row["model_prefix_probability"]:.2f}',v[f'gold_nll:{i}'],.8,f'gold_nll:{i}',ORANGE)
        c.para(t('True second-token NLL, scale 0–0.8. The modified objective fits a less dependent conditional. This is a finite counterexample.','真实第二词NLL，标尺0—0.8；修改后的目标拟合了依赖较弱的条件分布。这是有限反例。'))
        c.heading('Same error, different weights','同一条件误差，不同权重')
        for key,label in [('data_error',t('Data-prefix expected error','数据前缀期望误差')),('model_error',t('Model-prefix expected error','模型前缀期望误差'))]:c.metric(label,v[key],1,key,BLUE if key=='data_error' else ORANGE)
        c.para(t('Scale0–1; g=[0.1,0.9]. A zero denominator makes a ratio undefined, not successful.','标尺0—1，g=[0.1,0.9]；分母为零时比值无定义，不能标成功。'))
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
