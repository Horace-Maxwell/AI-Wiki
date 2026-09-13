"""Compute 011a figures from the exact bilingual MDX program.

Default input: pending-011 drafts. --production requires published MDX, never
falls back. Numerical JSON is immutable; redraws require renewed visual checks.
Shared drawing primitives are original repository code, not upstream assets.
"""
from pathlib import Path
import argparse, hashlib, importlib.util, itertools, json, math, re, types, unicodedata
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('drawing',ROOT/'scripts/render-structured-nlp-examples.py')
drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing)
Canvas=drawing.Canvas;BLUE=drawing.BLUE;TEAL=drawing.TEAL;ORANGE=drawing.ORANGE;GRAY=drawing.GRAY
TOPICS=('semantic-role-labeling','coreference','information-extraction','relation-extraction','sentiment-analysis','text-classification')


def compute(topic,production=False):
    def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011a/{topic}/{lang}.mdx')
    codes=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
    if len(codes[0])!=1 or codes[0]!=codes[1]:raise ValueError('Expected one identical complete bilingual MDX program')
    code=codes[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d={'programSHA256':hashlib.sha256(code.encode()).hexdigest(),'result':m.demo(),'metrics':{},'scope':'Computed original teaching examples, not corpus benchmarks or verified real-world claims.'}
    r=d['result'];v=d['metrics']
    if topic=='semantic-role-labeling':
        d['candidateScores']=[row[0] for row in r['example']['features']]
        for i,score in enumerate(d['candidateScores']):v[f'candidate:{i}']=score
        for i,p in enumerate(r['hand']['marginals']):v[f'hand:{i}']=p
    elif topic=='coreference':
        rows=r['map_forest_counterexample']['rows'];forests=[];masses={}
        for choices in itertools.product(*(range(len(row['antecedents'])) for row in rows)):
            parents=[row['antecedents'][k] for row,k in zip(rows,choices)];roots=[]
            for i,p in enumerate(parents):roots.append(i if p==-1 else roots[p])
            clusters=tuple(tuple(i for i,x in enumerate(roots) if x==root) for root in sorted(set(roots)))
            mass=math.prod(row['probabilities'][k] for row,k in zip(rows,choices))
            forests.append({'parents':parents,'clusters':clusters,'mass':mass});masses[clusters]=masses.get(clusters,0)+mass
        d['forests']=forests;d['partitions']=[{'clusters':k,'mass':val} for k,val in masses.items()]
        v['best_forest']=max(x['mass'] for x in forests);v['one_cluster']=masses[((0,1,2),)]
        for name in ('muc','b3','ceaf_e'):v[name]=r['split_example'][name]['f1']
    elif topic=='information-extraction':
        v['qualified']=r['qualified_score']['f1'];v['stripped']=r['context_stripped_score']['f1']
    elif topic=='relation-extraction':
        d['labels']=m.LABELS
        for i,p in enumerate(r['probabilities'][0]):v[f'class:{i}']=p
        for name in ('direction_error','other_inflation'):
            for metric in ('accuracy','macro_f1'):v[f'{name}:{metric}']=r[name][metric]
    elif topic=='sentiment-analysis':
        for name in ('with_negation','without_negation'):
            for metric in ('accuracy','macro_f1'):v[f'{name}:{metric}']=r[name][metric]
        for aspect,record in r['mixed_aspects']['aspects'].items():
            for sign in ('positive','negative'):v[f'{aspect}:{sign}']=record[sign]
    else:
        for name in ('majority','automatic','selective'):
            for metric in ('accuracy_all','coverage','accuracy_accepted'):v[f'{name}:{metric}']=r[name+'_metrics'][metric]
        for i,record in enumerate(r['automatic']):v[f'confidence:{i}']=max(record['probabilities'])
    return drawing.clean(d)


class Figure(Canvas):
    def __init__(self,w,title,zh):
        super().__init__(w,2000,title,'正文程序计算的教学例子；不是语料评测。' if zh else 'Computed from the article program; not a corpus benchmark.')
        self.y=35;self.zh=zh;self.text(20,self.y,title,'heading');self.y+=35
    def choose(self,en,zh):return zh if self.zh else en
    def para(self,value,cls='small',attrs=''):
        # Conservative widths for the four browser fallback fonts; preserve words.
        limit=(self.w-40)/(8 if cls=='mono' else 7.5);line='';units=0
        parts=re.findall(r'[\u2e80-\uffff]|[^\u2e80-\uffff\s]+\s*|\s+',value)
        for part in parts:
            size=sum(2 if unicodedata.east_asian_width(ch) in 'WF' else 1 for ch in part)
            if units+size>limit and line:self.text(20,self.y,line.rstrip(),cls,attrs=attrs);self.y+=20;line='';units=0
            line+=part;units+=size
        if line:self.text(20,self.y,line.rstrip(),cls,attrs=attrs);self.y+=20
        self.y+=8
    def heading(self,en,zh):
        self.y+=27;self.section(self.y,self.choose(en,zh));self.y+=32
    def metric(self,label,value,maximum,key,color=BLUE):
        self.bar(self.y,label,value,maximum,key,color);self.y+=55
    def loss(self,trace,maximum):
        self.heading('Training loss','训练损失');self.para(f'{trace[0]:.6f} → {trace[-1]:.6f}','mono');self.trace(trace,self.y,maximum);self.y+=155
    def finish(self):
        height=self.y+18
        return super().finish().replace(f'viewBox="0 0 {self.w} 2000"',f'viewBox="0 0 {self.w} {height}"').replace(f'<rect width="{self.w}" height="2000"',f'<rect width="{self.w}" height="{height}"')


def render(topic,d,zh,mobile):
    titles={'semantic-role-labeling':('Pick roles together','角色要一起选'),'coreference':('Links versus groups','选连线，还是选分组？'),'information-extraction':('Keep the qualifications','限定语不能丢'),'relation-extraction':('Which way does it point?','关系指向哪一边？'),'sentiment-analysis':('Good for which aspect?','到底是哪一点好？'),'text-classification':('Check the denominator','先看分母，再看准确率')}
    c=Figure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;r=d['result'];v=d['metrics']
    if topic=='semantic-role-labeling':
        c.para(' '.join(r['example']['tokens']),'mono');c.para(t('Given predicate: handed; supplied candidate spans.','给定谓词handed和候选区间。'))
        c.heading('Initial candidate scores','候选的初始分数')
        for i,(start,end,role) in enumerate(r['example']['spans']):
            label=f'{i}: '+ ' '.join(r['example']['tokens'][start:end])+' / '+role
            c.metric(label,v[f'candidate:{i}'],5,f'candidate:{i}',BLUE if i in r['initial']['selected'] else GRAY)
        c.para(t('Blue: selected jointly. Gray: excluded. Scores use scale 0–5; they are not probabilities.','蓝色为联合选择，灰色未选。标尺0—5；分数不是概率。'))
        c.para(t('Jo / ARG0 ties for the largest individual score, but Mina already uses ARG0. No duplicate core roles or overlapping spans.','Jo / ARG0并列单项最高分，但Mina已占ARG0。核心角色不能重复，区间不能重叠。'))
        c.heading('Three-candidate check','三个候选的手算核对');c.para(t('Legal set masses: 1, 2, 3, 5, 10. Z=21.','合法集合质量：1、2、3、5、10。Z=21。'),'mono')
        for i,label in enumerate(('a: 12/21','b: 3/21','c: 15/21')):c.metric(label,v[f'hand:{i}'],1,f'hand:{i}')
        c.para(t('Marginal inclusion probabilities; scale 0–1. Candidates are not mutually exclusive.','候选入选的边缘概率，标尺0—1；候选之间并非互斥。'))
        c.loss(r['loss_trace'],1)
    elif topic=='coreference':
        c.para(t('Three supplied mentions: 0, 1, 2. A dummy antecedent starts a new group.','给定三个提及0、1、2；dummy先行词开启新组。'))
        for i,row in enumerate(r['map_forest_counterexample']['rows']):
            c.para(f'{i}: '+', '.join(('dummy' if a==-1 else str(a))+f'={p:.2f}' for a,p in zip(row['antecedents'],row['probabilities'])),'mono')
        c.heading('Best links ≠ best grouping','最佳连线不等于最佳分组')
        for i,f in enumerate(d['forests']):
            c.para(' / '.join(''.join(map(str,g)) for g in f['clusters'])+f'  p={f["mass"]:.3f}  '+str(f['parents']),'mono',f'data-forest="{i}"')
        c.para(t('Parent arrays use -1 for dummy. Two different forests produce the group {0,1,2}.','父节点数组中-1表示dummy。两种不同连线都形成{0,1,2}。'))
        c.metric(t('Best forest: {0,1} {2}','最佳连线：{0,1} {2}'),v['best_forest'],1,'best_forest')
        c.metric(t('One group: sum of two forests','一个组：两种连线概率之和'),v['one_cluster'],1,'one_cluster',TEAL)
        c.heading('Same split, three scores','同一次拆分，三种评分');c.para(t('Gold {a,b,c}; predicted {a,b} {c}. Supplied partitions include singletons.','标准{a,b,c}，预测{a,b}{c}。输入分组包含单例。'))
        for key,label in [('muc','MUC F1'),('b3','B³ F1'),('ceaf_e','CEAF_e F1')]:c.metric(label,v[key],1,key)
        c.para(t('All bars use scale 0–1. This is not the official CoNLL file scorer.','条形标尺均为0—1；不是官方CoNLL文件评分器。'));c.loss(r['loss_trace'],3.5)
    elif topic=='information-extraction':
        c.para(t('Seven invented documents; a fixed entity registry and a narrow line grammar.','七份虚构文档；固定实体表与受限行文法。'))
        c.heading('Five extracted assertions','五条抽取记录')
        for claim in r['extraction']['claims']:
            attrs=f'data-claim="{claim["document"]}" data-start="{claim["span"][0]}" data-end="{claim["span"][1]}"'
            c.para(f'{claim["document"]} [{claim["span"][0]}, {claim["span"][1]}) / {claim["date"]}','mono',attrs)
            c.para(claim['fields']['subject']['surface']+' → '+claim['fields']['object']['surface'],'mono')
            polarity=t(claim['polarity'],'肯定' if claim['polarity']=='positive' else '否定');modality=t(claim['modality'],'可能' if claim['modality']=='possible' else '断言')
            c.para(polarity+' / '+modality+' / '+(claim['attribution'] or t('unattributed','未标引述来源')),'small',f'data-qualifiers="{claim["document"]}"');c.y+=8
        c.para(t('d0 and d1 contradict each other. Both source records remain; neither is verified as a real-world fact.','d0与d1互相矛盾。两条来源记录均保留；不因此验证现实真伪。'))
        c.heading('Two explicit rejections','两次明确拒绝')
        for rejection in r['extraction']['rejected']:c.para(rejection['document']+': '+t(rejection['reason'],{'invalid date':'无效日期','unsupported grammar':'不支持的文法'}[rejection['reason']]))
        c.heading('Score complete records','对完整记录评分')
        for key,label,score in [('qualified',t('Keep qualifiers','保留限定语'),r['qualified_score']),('stripped',t('Strip qualifiers','删除限定语'),r['context_stripped_score'])]:
            c.metric(label+' / F1',v[key],1,key,BLUE if key=='qualified' else ORANGE);c.para(f'TP={score["tp"]}, FP={score["fp"]}, FN={score["fn"]}','mono')
        c.para(t('Scale 0–1. Matching includes document, span and qualifiers; duplicate keys count once.','标尺0—1；匹配包含文档、区间和限定语，重复键只计一次。'))
    elif topic=='relation-extraction':
        pair=r['test'][0];c.para(' '.join(pair['sentences'][0]['tokens']),'mono');c.para(f'e1={pair["e1"]}; e2={pair["e2"]}','mono')
        c.heading('Direction is part of the label','方向也是标签的一部分')
        for i,label in enumerate(d['labels']):c.metric(label,v[f'class:{i}'],1,f'class:{i}')
        c.para(t('Synthetic query with supplied entity spans. New names, same training template; not evidence of semantic generalization.','给定实体区间的合成查询；人名换了，句型未变，不能据此判断语义泛化。'))
        c.heading('More OTHER can hide errors','更多OTHER会掩盖错误')
        for name,label in [('direction_error',t('4 pairs','4个实体对')),('other_inflation',t('24 pairs','24个实体对'))]:
            for metric,short in [('accuracy',t('accuracy','准确率')),('macro_f1',t('family macro F1','关系族宏F1'))]:c.metric(label+' / '+short,v[f'{name}:{metric}'],1,f'{name}:{metric}',TEAL if metric=='macro_f1' else BLUE)
        c.para(t('Twenty extra correct OTHER predictions. Same relation errors; two-family mean excludes OTHER but counts its mistakes.','增加20个正确OTHER预测。关系错误未变；两关系族均值排除OTHER，但保留其误报漏报。'))
        c.para(t('Bars: scale 0–1. Two families only, not the nine-relation official SemEval scorer.','条形标尺0—1。这里只含两个关系族，不是官方SemEval九关系评分器。'));c.loss(r['loss_trace'],2)
    elif topic=='sentiment-analysis':
        c.para('food good but service bad','mono');c.para(t('Positive and negative evidence are stored separately for each supplied aspect.','对每个给定方面，分别保留正面与负面证据。'))
        for aspect in ('food','service'):
            for sign in ('positive','negative'):c.metric(aspect+' / '+t(sign,'正面' if sign=='positive' else '负面'),v[f'{aspect}:{sign}'],2,f'{aspect}:{sign}',TEAL if sign=='positive' else ORANGE)
        c.para(t('Evidence magnitudes use scale 0–2, not probabilities.','证据量标尺0—2；不是概率。'))
        c.heading('Zero is not always neutral','总分为零，未必中性')
        conflict=r['cases'][3]['analysis']['aspects']['food'];neutral=r['cases'][2]['analysis']['aspects']['battery']
        for label,record in [('food',conflict),('battery',neutral)]:c.para(f'{label}: +{record["positive"]:g} / -{record["negative"]:g} → '+t(record['label'],'冲突' if record['label']=='conflict' else '中性'),'mono')
        c.heading('Keep the failures visible','错误也要摆出来')
        for i in (4,5):
            case=r['cases'][i];c.para(case['text'],'mono');c.para(t('Intended: ','设定意图：')+t(case['gold_intent'],'正面' if case['gold_intent']=='positive' else '负面')+t('; predicted: ','；预测：')+t(case['prediction'],'正面' if case['prediction']=='positive' else '负面'),attrs=f'data-case="{i}"')
        c.para(t('The sarcastic reading is an assigned intent; a short sentence can be ambiguous.','讽刺读法是例子设定的意图；短句本身可能有歧义。'))
        c.heading('Same accuracy, different errors','准确率相同，错误不同')
        for name,label in [('with_negation',t('Negation on','开启否定规则')),('without_negation',t('Negation off','关闭否定规则'))]:
            for metric,short in [('accuracy',t('accuracy','准确率')),('macro_f1','macro F1')]:c.metric(label+' / '+short,v[f'{name}:{metric}'],1,f'{name}:{metric}')
        c.para(t('Scores use scale 0–1 across six invented cases. No learned sarcasm detector.','评分标尺0—1，只有六个虚构例子；没有训练讽刺检测器。'))
        c.heading('A local rule calculation','一次局部规则计算');ev=r['intensifier']['evidence'][0];c.para('not very good','mono');c.para(f'{ev["base"]:g} × {ev["modifier"]:g} × -1 = {ev["value"]:g}','mono')
    else:
        c.para(t('Six synthetic test tickets. Vocabulary and priors come only from training data.','六条合成测试工单；词表和先验只来自训练数据。'))
        c.heading('Count all six tickets','先数全部六条工单')
        for name,label in [('majority',t('Majority: 2/6','多数类：2/6')),('automatic',t('Automatic: 4/6','全部作答：4/6')),('selective',t('Threshold 0.7: 3/6','阈值0.7：3/6'))]:c.metric(label,v[f'{name}:accuracy_all'],1,f'{name}:accuracy_all')
        c.heading('A smaller denominator','换了一个更小的分母')
        c.metric(t('Coverage: 3/6','覆盖率：3/6'),v['selective:coverage'],1,'selective:coverage',ORANGE)
        c.metric(t('Correct among accepted: 3/3','已接受答案准确率：3/3'),v['selective:accuracy_accepted'],1,'selective:accuracy_accepted',TEAL)
        c.para(t('Three abstentions still count in coverage and all-ticket accuracy. Bars use scale 0–1.','三次拒答仍计入覆盖率及全部工单准确率的分母。条形标尺0—1。'))
        c.heading('The three abstentions','三次拒答分别是什么？')
        for i in (3,4,5):
            c.para(' '.join(r['test'][i]['tokens']) or t('(empty ticket)','（空工单）'),'mono');c.metric(t('Maximum class probability','最大的类别概率'),v[f'confidence:{i}'],1,f'confidence:{i}',GRAY)
            c.para(t('Model top label: ','模型首选：')+r['automatic'][i]['top_label']+t('; gold: ','；标准：')+r['test'][i]['label'])
        c.para(t('Unknown words and an empty ticket both fall back to the class priors. A tied correct label is not understanding.','全未见词和空工单都退回类别先验；并列时碰巧选对不代表理解。'))
        c.heading('Choose smoothing on validation','平滑参数在验证集选择')
        for trial in r['validation_trials']:c.para(f'alpha={trial["alpha"]:g}; macro F1={trial["macro_f1"]:g}','mono')
        c.para(t('Tie rule picks the first alpha: 0.25. Threshold 0.7 is illustrative, not calibrated.','并列取第一个alpha：0.25。阈值0.7只用于演示，未经校准。'))
    c.para(t('Read assumptions and implementation alongside this figure.','请结合正文的假设和实现阅读此图。'))
    return c.finish()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--production',action='store_true');args=p.parse_args()
    for topic in TOPICS:
        d=compute(topic,args.production);folder=ROOT/'public/examples/nlp'/topic;folder.mkdir(parents=True,exist_ok=True);path=folder/'data.json'
        if path.exists():
            if not drawing.equivalent(d,json.loads(path.read_text())):raise ValueError(f'Preserve changed numeric data before creating a new version: {path}')
        else:
            with path.open('x') as out:json.dump(d,out,ensure_ascii=False,indent=2,allow_nan=False);out.write('\n')
        for lang in ('en','zh'):
            for mobile in (False,True):(folder/(lang+('-mobile' if mobile else '')+'.svg')).write_text(render(topic,d,lang=='zh',mobile))
        print(topic+': four computed SVGs')
if __name__=='__main__':main()
