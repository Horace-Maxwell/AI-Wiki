"""One-time 010aa registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Source/library material is not executed or copied.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-010'
TOPICS=('bag-of-words','tf-idf','smoothing-language-models')
METHODS={
'bag-of-words':'Codex single-AI-author technical check: scoped IR/scikit-learn count representation, six paired equations, fixed training vocabulary, CF versus DF, CSR reconstruction and entry-not-byte comparison, deterministic representation collisions, explicit preprocessing/OOV policies, bounded hashing/string-cost complexity and four explained exercises. Original supplied documents and weights; not classifier quality or library execution. Production browser acceptance recorded separately.',
'tf-idf':'Codex single-AI-author technical check: scoped IR and pinned scikit-learn 1.7.2 definitions, six paired equations, named IDF variants, count/TF/normalization/scoring order, zero-vector and retrieval policies, cosine hand calculation, corpus and log-base changes, dense implementation complexity and four explained exercises. Original four-document data; no relevance benchmark, library execution or invention attribution.',
'smoothing-language-models':'Codex single-AI-author technical check: scoped SLP August19,2026 and 1998 TR-10-98 definitions, eleven paired equations, add-k/interpolation/Witten-Bell/absolute mass, single-discount interpolated bigram KN continuation and empirical marginal identity, unnormalized backoff rejection, partial Good-Turing diagnostic, UNK support, EOS/event-weighted likelihood, exact-rational versus floating logs, complexity and four explained exercises. Not modified KN, complete Katz, a natural-language benchmark or human peer review.'}
CHECKS={
'bag-of-words':[
{'en':'Compared both languages and program: complete 4×6 matrix, CF/DF, fixed training-only vocabulary, binary multiplicity, stop-before-ngram adjacency, unknown-feature accounting, arbitrary deterministic functions on identical vectors and the abaca/acaba bigram collision. Six equations and four explained exercises correspond.', 'zh':'逐节对照双语与程序：完整4×6矩阵、CF/DF、训练限定固定词表、二值重复、先停用后成对的相邻关系、未知特征核账、相同向量上的任意确定性函数及abaca/acaba碰撞；六公式与四解释习题对应。'},
{'en':'Formal suite executes production MDX:18 original prototype checks,3 article hand/boundary/identity cases and6 publication checks. Sparse storage compares27 entries with24 dense cells, not bytes. Complexity includes empty-document traversal and explicit fixed-stop-list/string-cost assumptions.', 'zh':'正式测试执行生产MDX：18项原型检查、3项正文手算/边界/恒等检查与6项出版检查。稀疏存储比较27条目与24稠密单元，不是字节；复杂度计入空文档遍历及固定停用词表/字符串成本假设。'}],
'tf-idf':[
{'en':'Compared both languages: pure-log, smoothed-plus-one and unsmoothed-plus-one IDF, separate natural-log sublinear TF, L1/L2 and dot/cosine, empty/all-OOV/zero-IDF causes, defined retrieval zero policy, fixed/refitted reference statistics and log-base effects. Six equations and four explained exercises correspond.', 'zh':'逐节对照双语：纯对数、平滑加一和非平滑加一IDF，独立自然对数次线性TF，L1/L2与点积/余弦，空/全OOV/零IDF成因，明确零检索政策，固定/重拟合参考统计及换底影响；六公式与四解释习题对应。'},
{'en':'Formal suite executes production MDX:18 original prototype checks,3 article hand/boundary/identity cases and6 publication checks. Independent cosine3/sqrt(10), raw dot6*(ln2)^2 and corpus-shift weights checked. Dense implementation and materialized diagnostic costs are stated; empty reference documents count toward N.', 'zh':'正式测试执行生产MDX：18项原型检查、3项正文手算/边界/恒等检查与6项出版检查。独立核余弦3/sqrt(10)、原始点积6*(ln2)^2及语料变化权重；说明稠密实现和物化诊断开销，空参考文档计入N。'}],
'smoothing-language-models':[
{'en':'Compared both languages: one BOS history and one EOS target, exact add-k and mixture mass, constant-D removed mass, predecessor-type continuation and KN marginal cancellation, Stupid Backoff61/45 rejection, missing Good-Turing buckets, untrained/trained UNK, zero probability versus numerical underflow, and development-only grid selection. Eleven equations and four explained exercises correspond.', 'zh':'逐节对照双语：一个BOS历史与一个EOS目标、加k及混合质量、固定D扣除质量、前驱种类续接及KN边缘抵消、Stupid Backoff61/45拒绝、Good-Turing缺桶、未训练/已训练UNK、零概率与数值下溢、仅开发集网格选择；十一公式与四解释习题对应。'},
{'en':'Formal suite executes production MDX:20 original prototype checks,3 article hand/boundary/identity cases and6 publication checks. Exact Fraction mass and KN marginals across four discounts, event counts, independent fractions, finite logs at tiny alpha and known sentence perplexity checked. Training includes sentence/EOS traversal and sorted vocabulary; rational bit-cost caveat retained.', 'zh':'正式测试执行生产MDX：20项原型检查、3项正文手算/边界/恒等检查与6项出版检查。核精确Fraction质量、四折扣KN边缘、事件数、独立分数、极小alpha有限对数及已见句困惑度。训练计入句子/EOS遍历与词表排序，保留有理数位成本说明。'}]}

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'publication-input-010aa.json').read_text())
    assert evidence['status']=='passed' and evidence['totalTests']==84
    browser=json.loads((PENDING/'figures-010aa/browser-passed.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-010aa/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-010aa'/topic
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
            'checks':CHECKS[topic]+[{'en':'Four original SVGs bind the exact MDX results; seven figure tests check data, arithmetic, bars and bilingual references. Isolated18 language/width combinations and four fallback fonts passed after a recorded English-label repair. Actual desktop/mobile screenshots inspected. Full article browser acceptance recorded separately; no human peer review or upstream code execution.',
                'zh':'四张原创SVG绑定实际MDX结果，七项图检查核数据、算术、条形及双语引用。隔离18种语言/宽度组合、四种备用字体验证通过，保留英文标签修正记录；实际查看桌面/手机截图。完整文章浏览器验收另记，无人工同行审校或上游代码执行。'}],
            'files':{lang:sha(new[folder/f'{lang}.mdx']) for lang in ('en','zh')},
            'dependencies':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in assets}}
    for name,value in containers.items():changed[ROOT/'src/data'/name]=encoded(value)
    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen=set()
    for meta in metadata.values():
        for s in meta['sources']:
            assert s['id'] not in seen and not re.search(r"['\"]"+re.escape(s['id'])+r"['\"]",original),s['id']
            seen.add(s['id']);values=[json.dumps(s[k],ensure_ascii=False) if k in s else 'undefined' for k in ('id','title','authors','url','kind','year','accessed','note')]
            rows.append('['+', '.join(values)+'],')
    assert len(rows)==9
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
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_text_feature_figures.py',ROOT/'tests/test_text_feature_figure_bindings_ml_articles.py']:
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
        acceptance=json.loads((PENDING/'stage-validation-010aa.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==90
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered three topics and nine sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
