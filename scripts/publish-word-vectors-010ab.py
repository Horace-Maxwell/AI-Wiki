"""One-time 010ab registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-010'
TOPICS=('word2vec','glove','fasttext')
METHODS={'word2vec': 'Codex single-AI-author technical check: scoped architecture and negative-sampling papers plus pinned author C; nine paired equations, event versus center normalization, strict mean-CBOW gradients, full softmax versus binary SGNS and noise policies, normalized hierarchical paths with a three-leaf depth counterexample, stable arithmetic, actual dense complexity and four explained exercises. Original fixed-window toy data and deterministic batch objectives; not semantic quality, C reproduction or human peer review.', 'glove': 'Codex single-AI-author technical check: scoped original GloVe method and pinned author counting/objective code; eight paired equations, ordered inverse-distance counts, positive-only half weighted-square objective, teaching xmax3 versus paper100, gradients, nonidentifiability with preserved cross-scores and changed cosine, actual dense complexity and four explained exercises. Original small deterministic batch fitting; not author optimizer or semantic benchmark.', 'fasttext': 'Codex single-AI-author technical check: scoped subword and supervised-classifier papers plus pinned author dictionary/model/export/noise/matrix code; eight paired equations, repeated subword occurrences, signed-byte hash, known versus OOV rows, sum/mean strict chain rule versus library scaling, square-root noise and positive exclusion, shared-bucket counterexample, classifier formula as explanation only, dense costs and four explained exercises. No full classifier or author-training reproduction; no semantic or human-peer-review claim.'}
CHECKS={'word2vec': [{'en': 'Both languages align on nine displayed equations, four explained exercises and three scoped sources. Checked 28 skip-gram versus21 CBOW events, M/T normalization, duplicate input/noise accumulation, three equal-probability Huffman leaves and mean depth5/3 greater than log2(3). Kept the distinctions between positive hits, exclusion, resampling and the pinned C skip behavior.', 'zh': '双语九组显示公式、四解释习题与三项限定来源对应。核28个skip-gram与21个CBOW事件、M/T归一化、重复输入/噪声累加、三等概率Huffman叶与平均深度5/3大于log2(3)。保留正样本命中、排除重抽与固定C跳过政策的区别。'}, {'en': 'Production suite executes actual MDX:20 original gradient/boundary tests,3 article math cases and6 publication checks. Finite differences, zero-output hand gradients, fixed-noise loss endpoints and exponent laws verified. Dense allocation/validation costs remain stated; the training curves do not rank semantic quality.', 'zh': '正式测试执行实际MDX：20项原型梯度/边界、3项正文数学与6项出版检查。核中心差分、零输出手算梯度、固定噪声损失端点和幂次分布。保留稠密分配/校验成本，训练曲线不排名语义质量。'}], 'glove': [{'en': 'Both languages align on eight displayed equations, four explained exercises and three scoped sources. Recounted sentence-bounded symmetric inverse-distance cells, including repeated-token diagonals; derived f-weighted residual gradients and log-ratio example. Zero observations are excluded rather than targets at zero; half scaling and xmax3 are explicit teaching choices.', 'zh': '双语八组显示公式、四解释习题与三项限定来源对应。重新按句界核对称距离倒数格及重复词对角线；推导f加权残差梯度与对数比例例。零观测格排除而不是回归到0，半系数与xmax3明确为教学口径。'}, {'en': 'Production suite executes actual MDX:20 original checks,3 article math cases and6 publication checks. Checked all parameter gradients, zero-observation objective, gauge transformations and cosine1/sqrt(2) to4/sqrt(17) with unchanged cross-scores. Loss5.584310 to0.002498 is this toy fit, not a semantic evaluation.', 'zh': '正式测试执行实际MDX：20项原型、3项正文数学与6项出版检查。核全部参数梯度、零观测目标、参数变换与交叉得分不变时余弦从1/sqrt(2)到4/sqrt(17)。5.584310到0.002498仅为此玩具拟合，不是语义评测。'}], 'fasttext': [{'en': 'Both languages align on eight displayed equations, four explained exercises and seven scoped sources. Kept character versus word n-grams, supervised classification versus subword training, whole-word versus bucket rows, codepoint versus byte rules, paper sum versus pinned mean/gradient scaling, square-root noise and positive-target resampling distinct.', 'zh': '双语八组显示公式、四解释习题与七项限定来源对应。区分字符与词n-gram、监督分类与子词训练、整词与桶行、码点与字节规则、论文sum与固定库mean/梯度缩放、平方根噪声及正样本命中重抽。'}, {'en': 'Production suite executes actual MDX:20 original checks,3 article math cases and6 publication checks. Checked repeated-row sum/mean gradients, signed-byte hashes, cats8/8/7, catlike13/6/3 and Tokyo3/2/0 occurrence counts, untouched/random OOV buckets and a one-bucket equal-vector counterexample. Supervised BAx normalization/rank is a mathematical example, not an implemented classifier.', 'zh': '正式测试执行实际MDX：20项原型、3项正文数学与6项出版检查。核重复行sum/mean梯度、有符号哈希、cats8/8/7、catlike13/6/3、東京3/2/0贡献次数、未更新随机OOV桶及单桶同向量反例。监督BAx归一化/秩仅为数学例，不冒充已实现分类器。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'publication-input-010ab.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==89
    browser=json.loads((PENDING/'figures-010ab/browser-passed.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-010ab/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-010ab'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind']=='concept' and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-08',reviewMethod=METHODS[topic],reviewRecord=topic)
            body=('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n'+text[match.end():]).encode()
            new[folder/f'{locale}.mdx']=body;new[ROOT/f'src/content/articles/{locale}/{topic}.mdx']=body
        new[folder/'metadata.json']=(draft/'metadata.json').read_bytes()
        test=ROOT/f'tests/test_{topic.replace("-","_")}_ml_articles.py';test_bytes=test.read_bytes();ast.parse(test_bytes)
        code=re.search(r'```python\n(.*?)\n```',new[folder/'en.mdx'].decode(),re.S)[1]+'\n'
        assert code==re.search(r'```python\n(.*?)\n```',new[folder/'zh.mdx'].decode(),re.S)[1]+'\n'
        module=types.ModuleType(topic);exec(compile(code,topic,'exec'),module.__dict__)
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(module.demo());new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':'intermediate','objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/nlp'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-08','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':s['note']['en']} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en':'Four original SVGs bind the exact MDX results; eight figure tests check data, arithmetic, bars and bilingual references. Isolated18 language/width combinations and four fallback fonts passed after isolating the harness from the Astro development toolbar. Actual desktop/mobile screenshots inspected. Full article browser acceptance recorded separately; no human peer review or upstream code execution.',
                'zh':'四张原创SVG绑定实际MDX结果，八项图检查核数据、算术、条形及双语引用。隔离18种语言/宽度组合、四种备用字体验证通过，保留隔离检查页开发工具栏遮挡及XML入口失败记录；实际查看桌面/手机截图。完整文章浏览器验收另记，无人工同行审校或上游代码执行。'}],
            'files':{lang:sha(new[folder/f'{lang}.mdx']) for lang in ('en','zh')},
            'dependencies':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in assets}}
    for name,value in containers.items():changed[ROOT/'src/data'/name]=encoded(value)
    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen=set()
    for meta in metadata.values():
        for s in meta['sources']:
            assert s['id'] not in seen and not re.search(r"['\"]"+re.escape(s['id'])+r"['\"]",original),s['id']
            seen.add(s['id']);values=[json.dumps(s[k],ensure_ascii=False) if k in s else 'undefined' for k in ('id','title','authors','url','kind','year','accessed','note')]
            rows.append('['+', '.join(values)+'],')
    assert len(rows)==13
    changed[source_path]=prepend(original,'const rows: Row[] = [',rows).encode()
    quiz=ROOT/'src/data/checks.ts';changed[quiz]=prepend(quiz.read_text(),'export const checks: Record<string, KnowledgeCheck> = {',
        [json.dumps(t)+': '+json.dumps(m['quiz'],ensure_ascii=False)+',' for t,m in metadata.items()]).encode()
    relationships=ROOT/'src/data/relationships.ts';original=relationships.read_text()
    text=prepend(original,'export const prerequisites: Record<string, string[]> = {',
        [json.dumps(t)+': '+json.dumps(m['prerequisites'])+',' for t,m in metadata.items()])
    pairs=[];seen=set()
    for topic,meta in metadata.items():
        for other in meta['related']:
            key=tuple(sorted((topic,other)))
            if key not in seen and json.dumps([topic,other]) not in original and json.dumps([other,topic]) not in original:
                pairs.append(json.dumps([topic,other])+',');seen.add(key)
    changed[relationships]=prepend(text,'export const relatedPairs: [string, string][] = [',pairs).encode()
    for path in new:assert not path.exists(),('Refusing overwrite',path)
    return new,changed

def stage_at(stage,new,changed):
    assert not stage.exists(),'A fresh stage directory is required'
    stage.mkdir(parents=True)
    for locale in ('en','zh'):
        dest=stage/f'src/content/articles/{locale}';dest.mkdir(parents=True)
        for p in (ROOT/f'src/content/articles/{locale}').glob('*.mdx'):(dest/p.name).symlink_to(p)
    (stage/'public').mkdir();(stage/'public/examples').symlink_to(ROOT/'public/examples',target_is_directory=True)
    (stage/'tests').mkdir()
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_word_vector_figures.py',ROOT/'tests/test_word_vector_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    for path,data in (new|changed).items():
        out=stage/path.relative_to(ROOT);out.parent.mkdir(parents=True,exist_ok=True)
        with out.open('xb') as f:f.write(data)
    print(f'Staged candidate at {stage}; no production or frozen repository files changed.')

def main():
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group()
    group.add_argument('--stage',type=Path);group.add_argument('--apply',action='store_true');args=parser.parse_args()
    new,changed=prepare()
    if args.stage:stage_at(args.stage.resolve(),new,changed)
    elif args.apply:
        acceptance=json.loads((PENDING/'stage-validation-010ab.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==95
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered three topics and thirteen sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
