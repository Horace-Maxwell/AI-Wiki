"""Compute four NLP-task figures from exact bilingual MDX programs.

Default: 011d drafts. --production requires actual production articles, with no
fallback. Numeric data is immutable; SVG redraws require fresh visual review.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,math,re,types
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('drawing',ROOT/'scripts/render-language-task-examples.py')
drawing=importlib.util.module_from_spec(spec);spec.loader.exec_module(drawing)
TOPICS=('text-summarization','question-answering','reading-comprehension','natural-language-inference')
BLUE=drawing.BLUE;TEAL=drawing.TEAL;ORANGE=drawing.ORANGE;GRAY=drawing.GRAY


def compute(topic,production=False):
    def path(lang):return ROOT/(f'src/content/articles/{lang}/{topic}.mdx' if production else f'editorial/pending-011/drafts-011d/{topic}/{lang}.mdx')
    blocks=[re.findall(r'```python\n(.*?)\n```',path(lang).read_text(),re.S) for lang in ('en','zh')]
    if len(blocks[0])!=1 or blocks[0]!=blocks[1]:raise ValueError('One identical bilingual program required')
    code=blocks[0][0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path('en')),'exec'),m.__dict__)
    d=dict(programSHA256=hashlib.sha256(code.encode()).hexdigest(),result=m.demo(),metrics={},traces={},
           scope='Original small computations from the current article program; no held-out corpus performance or paper reproduction.')
    r=d['result'];v=d['metrics']
    if topic=='text-summarization':
        for i,value in enumerate(r['scores']):v[f'centrality:{i}']=value
        v['budget_fraction']=r['summary']['used_tokens']/18
        v['summary_f1']=r['rouge1']['f1'];v['negation_f1']=r['negation_example']['rouge1']['f1']
    elif topic=='question-answering':
        for depth in ('depth1','depth2'):
            for metric in ('support_recall','coverage','accuracy_when_answered'):v[f'{depth}:{metric}']=r[depth][metric]
        d['evidence']=r['depth2']['rows'][0]['prediction']['evidence'][0]
        for i,row in enumerate(r['depth2']['rows'][0]['prediction']['retrieved']):v[f'retrieval:{i}']=row['score']
    elif topic=='reading-comprehension':
        for i,value in enumerate(r['hand']['probabilities']):v[f'legal:{i}']=value
        v['illegal_mass']=r['hand']['independent_illegal_mass']
        v['answer_probability']=r['answer']['span_probability'];v['null_probability']=r['answer']['null_probability']
        x=m.distribution([0.,0.],[0.,0.],1.,max_length=2)
        d['decisionExample']={'singleSpanScore':0,'nullScore':1,'spanCount':3,'decoder':m.decode('Ada Bo',[0.,0.],[0.,0.],null_score=1,max_length=2)['status']}
        v['combined_span_probability']=float(sum(x['probabilities'][1:]));v['decision_null_probability']=float(x['probabilities'][0])
    else:
        for case in ('rule_and_fact','converse','role_reversal','no_existential_import'):
            row=r['cases'][case];v[case]=row['supporting_worlds']/row['premise_worlds']
    return drawing.drawing.clean(d)


def render(topic,d,zh,mobile):
    titles={'text-summarization':('What the summary leaves out','摘要漏掉了什么'),
            'question-answering':('Relevant is not yet supported','相关，还不等于有依据'),
            'reading-comprehension':('Which spans can be answers?','哪些区间能成为答案？'),
            'natural-language-inference':('Same words, new roles','词语相同，关系不同')}
    c=drawing.Figure(360 if mobile else 640,titles[topic][zh],zh);t=c.choose;r=d['result'];v=d['metrics']
    if topic=='text-summarization':
        c.para(t('Five invented sentences; Jaccard graph and a greedy word-budget rule.','五条虚构句子；Jaccard图与贪心词数预算规则。'))
        c.heading('Sentence centrality','句子中心性')
        names=[t('0: opening','0：开放'),t('1: school visitors','1：学校访客'),t('2: repair','2：维修'),t('3: rain delay','3：雨天延误'),t('4: no public visits','4：不接待公众')]
        for i,label in enumerate(names):c.metric(label,v[f'centrality:{i}'],1,f'centrality:{i}',BLUE if i in r['summary']['source_order'] else GRAY)
        c.para(t('Scale 0–1. Blue sentences are selected. Centrality is not a probability of usefulness.','标尺0—1；蓝色句子被选中。中心性不是有用性的概率。'))
        c.heading('The restriction was omitted','参观限制被遗漏')
        c.metric(t('Used tokens: 12/18','已用词元：12/18'),v['budget_fraction'],1,'budget_fraction',TEAL)
        c.para(t('Selected source indices: 0, 2. Six remaining tokens cannot fit any other full sentence.','选中源句索引0、2；剩余六词元放不下另外任何完整句子。'))
        c.heading('High overlap can miss negation','高重合也会漏掉否定')
        c.para(r['negation_example']['reference'],'mono', 'data-negation="reference"')
        c.para(r['negation_example']['candidate'],'mono', 'data-negation="candidate"')
        c.metric(t('Deleted No: F1=12/13','删去No：F1=12/13'),v['negation_f1'],1,'negation_f1',ORANGE)
        c.metric(t('Selected summary: F1=7/12','所选摘要：F1=7/12'),v['summary_f1'],1,'summary_f1',GRAY)
        c.para(t('Both use single-reference unigram overlap, scale 0–1. They use different references and are not a method comparison or truth score.','均为单参考unigram重合，标尺0—1。两例参考不同，不能当方法优劣比较或真值评分。'))
    elif topic=='question-answering':
        c.para(t('Question: Where is River Hall? Four invented documents; a strict fact reader.','问题：River Hall在哪里？四份虚构文档，加限定事实读者。'))
        c.heading('A distractor ranks first','干扰文档排第一')
        for i,label in enumerate([t('Repeated name, no location','名称重复，没有位置'),t('Short supporting statement','简短的支持陈述')]):c.metric(label,v[f'retrieval:{i}'],1,f'retrieval:{i}',GRAY if i==0 else BLUE)
        c.para(t('Cosine scale 0–1 for these nonnegative vectors; not answer confidence.','这些非负向量的余弦标尺0—1，不是答案信心。'))
        c.heading('Support versus accuracy','支持增加，已答准确率不变')
        for depth,en,cn in [('depth1','k=1','k=1'),('depth2','k=2','k=2')]:
            c.para(t(en,cn),'mono')
            for metric,english,chinese in [('support_recall','Support recall','支持召回'),('coverage','Answer coverage','回答覆盖'),('accuracy_when_answered','Answered-only accuracy','已回答准确率')]:
                c.metric(t(english,chinese),v[f'{depth}:{metric}'],1,f'{depth}:{metric}',BLUE if depth=='depth2' else GRAY)
        c.para(t('Scale 0–1. Two answerable questions, three total questions. Always declare the denominator.','标尺0—1；可回答题两道，总题数三道。各指标必须说明分母。'))
        c.heading('Keep the source attached','保留答案的出处')
        e=d['evidence'];c.para(e['quote'],'mono','data-evidence="quote"');c.para(f"{e['document_id']}: [{e['start']},{e['end']})",'mono','data-evidence="location"')
        c.para(t('Python character interval. Contradictory locations trigger abstention; increasing k does not guarantee improvement.','Python字符区间。冲突位置触发拒答；增加k不保证改善。'))
    elif topic=='reading-comprehension':
        c.para(t('Endpoint scores are supplied manually. This is an output layer, not a trained language reader.','端点分数手工给定；这是输出层，不是训练好的语言读者。'))
        c.heading('Legal spans plus NULL','合法区间加NULL')
        c.para('a=log[1,4,1]; b=log[4,1,1]','mono');c.para('c=log 2; L=2; Z=16','mono')
        for i,span in enumerate(r['hand']['spans']):
            label='NULL' if span is None else f'[{span[0]},{span[1]}]'
            c.metric(label,v[f'legal:{i}'],1,f'legal:{i}',GRAY if i==0 else BLUE)
        c.para(t('Joint probabilities, scale 0–1. Token endpoints are inclusive.','联合概率，标尺0—1；词元区间包括两个端点。'))
        c.metric(t('Independent illegal mass:11/18','独立端点非法质量：11/18'),v['illegal_mass'],1,'illegal_mass',ORANGE)
        c.para(t('Independent maxima [1,0] are invalid. This mass belongs to a different endpoint distribution.','独立最大值[1,0]非法；上述非法质量属于另一种端点分布。'))
        c.heading('An exact evidence interval','精确证据区间')
        c.para(r['passage'],'mono');answer=r['answer'];c.para(f"{answer['answer']}: [{answer['character_span'][0]},{answer['character_span'][1]})",'mono','data-answer="evidence"')
        for key,en,cn in [('answer_probability','Chosen span','选中区间'),('null_probability','NULL','NULL')]:c.metric(t(en,cn),v[key],1,key,BLUE if key=='answer_probability' else GRAY)
        c.para(t('New example: endpoint index 5 scores 3 at both ends; L=3. Character interval excludes the right endpoint.','另一个例子：端点索引5两端各3分，L=3。字符区间不含右端点。'))
        c.heading('Best span versus combined mass','最佳区间与汇总质量')
        for key,en,cn in [('combined_span_probability','All three spans combined','三个区间合计'),('decision_null_probability','NULL','NULL')]:c.metric(t(en,cn),v[key],1,key,ORANGE if key=='combined_span_probability' else GRAY)
        c.para(t('Separate two-token case: each span scores 0, NULL scores 1. Best-span decoding abstains although the combined span mass wins. These probabilities are uncalibrated.','独立的两词元例子：各区间0分，NULL为1分。最佳区间规则拒答，尽管区间总质量占优。这些概率未经校准。'))
    else:
        c.para(t('Explicit logic on Ada and Bo; eight ground atoms, 256 possible worlds. No automatic sentence parsing.','显式逻辑式，域为Ada与Bo；八个基原子、256个可能世界。没有自动句法解析。'))
        c.heading('How many premise worlds support H?','多少前提世界支持假设？')
        labels={'rule_and_fact':('Dog → animal','狗 → 动物'),'converse':('Animal → dog?','动物 → 狗？'),'role_reversal':('Reverse follows?','反向跟随？'),'no_existential_import':('A dog must exist?','一定存在狗？')}
        labelzh={'entailment':'蕴含','neutral':'中立','contradiction':'矛盾'}
        for key,(en,cn) in labels.items():
            row=r['cases'][key];c.metric(t(en,cn),v[key],1,key,BLUE if row['label']=='entailment' else ORANGE)
            label=labelzh[row['label']] if zh else row['label']
            c.para(t(f"{row['supporting_worlds']} support / {row['premise_worlds']} premise worlds; {row['refuting_worlds']} refute. {label}.",f"{row['premise_worlds']}个前提世界：{row['supporting_worlds']}支持、{row['refuting_worlds']}反驳；{label}。"),'small',f'data-case="{key}"')
        c.para(t('Bars show support fractions, scale 0–1, not confidence in real-world truth. Each case uses different premises.','条形为支持比例，标尺0—1，不是现实真假的信心。各例前提不同。'))
        c.heading('Word overlap loses argument order','词重合丢掉论元方向')
        for key in ['premise','hypothesis']:c.para(r['role_reversal_text'][key],'mono',f'data-role="{key}"')
        c.para(t('Shortcut: entailment. Explicit semantics: neutral, 64 supporting and 64 refuting worlds.','捷径判蕴含；显式语义为中立，支持与反驳各64个世界。'))
        c.heading('Two boundaries to keep visible','两条不能省略的边界')
        c.para(t('Inconsistent premises have zero models and a separate status. Finite-domain success is not an arbitrary-domain proof.','不一致前提没有模型，另给状态；有限域成立不等于任意域证明。'))
        c.para(t('HANS binary evaluation merges neutral and contradiction into non-entailment; the meanings remain distinct.','HANS二分类把中立、矛盾合并为非蕴含；两种含义仍不同。'))
    c.para(t('Assumptions and independent checks are in the article.','假设和独立检查见正文。'))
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
