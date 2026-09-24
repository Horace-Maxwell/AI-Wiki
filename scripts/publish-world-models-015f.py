"""One-time 015f registration; stage and execute formal tests before --apply.

Preserves the written drafts and creates six immutable payloads per topic in
separate frozen folders. Cached upstream source is not executed or copied; the teaching program is original.
Refuses already published/frozen topics. Never rerun to repair a publication.
"""
from pathlib import Path
import argparse,ast,hashlib,json,re,types,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];PENDING=ROOT/'editorial/pending-015'
TOPICS=('world-models',)
METHODS={'world-models': 'Single AI author. Scoped reading: Official13-page NeurIPS31 PDF. Read2–6 and first850 characters of page1 for identity; viewed4. Distinguish real-environment car controller training from in-model VizDoom training; temperature/transfer results are not universal guarantees. No complete appendix audit or benchmark reproduction. First submitted2019-12-03; selected v3 dated2020-03-17, marked ICLR2020. This revision is not the DreamerV3 algorithm. Read pages2–6 of20 and first850 characters of page1 for identity; viewed6. Inference/imagination, ELBO and behavior training checked; not all appendices or benchmarks. Fixed2021-05-03 commit. All65 README and19 MIT license lines; dreamer.py132–211/238–288, models.py10–82, tools.py316–340. Author TF2 version, distinct from the linked original TF1 implementation. KL, imagination interfaces and lambda returns checked; no upstream copying, installation or execution. Eight paired equations and four explained exercises. Observation-conditioned inference and observation-free prediction separated; KL direction, beta1 ELBO conditions and finite lambda bootstrap checked independently. Actual PCA/least-squares world model and CEM controller evaluated on all8seeds, with13 control/program checks plus3 probabilistic derivations. Independent one-step control oracle and closed-form trajectories; no real environment in imagination.1D optimism changes sign;2D exactness is designed into the linear task. No VAE/RSSM/Dreamer benchmark reproduction.'}
CHECKS={'world-models': [{'en': 'Observation-conditioned inference and observation-free prediction separated; KL direction, beta1 ELBO conditions and finite lambda bootstrap checked independently. Actual PCA/least-squares world model and CEM controller evaluated on all8seeds, with13 control/program checks plus3 probabilistic derivations. Independent one-step control oracle and closed-form trajectories; no real environment in imagination.1D optimism changes sign;2D exactness is designed into the linear task. No VAE/RSSM/Dreamer benchmark reproduction.', 'zh': '区分带观察推断与无未来观察的预测；独立核KL方向、beta1的ELBO条件与有限lambda自举。真实PCA/最小二乘模型+CEM控制器保留全部8种子，13程序/控制加3概率推导检查。独立单步最优控制与闭式轨迹，真实环境不进想象；1D乐观性变号，2D精确性来自线性任务构造，不冒称VAE/RSSM/Dreamer基准复现。'}]}
SOURCE_LOCATORS={}
def compact(result):
 return {**result,'variants':[{k:v for k,v in row.items() if k not in ('real_returns','dream_returns')} for row in result['variants']]}
def demo_output(module):return compact(module.experiment())
def figure_default(topic,data):return compact(data['result']['runs'][0])

def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode()
def prepend(text,marker,rows):
    assert text.count(marker)==1,marker
    return text.replace(marker,marker+'\n'+''.join('  '+row+'\n' for row in rows),1)

def prepare():
    evidence=json.loads((PENDING/'checkpoint-015f-integrated.json').read_text())
    assert evidence['status']=='integrated-checkpoint-passed' and evidence['totalChecks']==24
    browser=json.loads((PENDING/'figure-evidence-015f/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==6 and not browser['errors']
    for name,digest in evidence['files'].items():assert sha((ROOT/name).read_bytes())==digest,('Stale evidence',name)
    metadata={t:json.loads((PENDING/f'drafts-015f/{t}/metadata.json').read_text())[t] for t in TOPICS}
    containers={name:json.loads((ROOT/'src/data'/name).read_text()) for name in ('topic-guides.json','aliases.json','reviews.json')}
    for name,value in containers.items():assert not set(TOPICS)&value.keys(),('Already registered',name)
    new={};changed={}
    for topic,meta in metadata.items():
        folder=PENDING/topic;draft=PENDING/'drafts-015f'/topic
        assert not folder.exists(),('Already frozen',topic)
        for locale in ('en','zh'):
            text=(draft/f'{locale}.mdx').read_text();match=re.match(r'^---\n(.*?)\n---\n',text,re.S);front=json.loads(match[1])
            assert front['kind'] in ('concept','engineering') and front['review']=='written' and front['topic']==topic and front['locale']==locale
            front.update(review='checked',reviewedAt='2026-09-23',reviewMethod=METHODS[topic],reviewRecord=topic)
            body=('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n'+text[match.end():]).encode()
            new[folder/f'{locale}.mdx']=body;new[ROOT/f'src/content/articles/{locale}/{topic}.mdx']=body
        new[folder/'metadata.json']=(draft/'metadata.json').read_bytes()
        test=ROOT/f'tests/test_{topic.replace("-","_")}_ml_articles.py';test_bytes=test.read_bytes();ast.parse(test_bytes)
        code=re.search(r'```python\n(.*?)\n```',new[folder/'en.mdx'].decode(),re.S)[1]+'\n'
        assert code==re.search(r'```python\n(.*?)\n```',new[folder/'zh.mdx'].decode(),re.S)[1]+'\n'
        module=types.ModuleType(topic);exec(compile(code,topic,'exec'),module.__dict__)
        snapshot=json.loads((ROOT/'public/examples/generative'/topic/'data.json').read_text())
        from math import isclose
        def same(a,b):
            if isinstance(a,dict):return isinstance(b,dict) and a.keys()==b.keys() and all(same(v,b[k]) for k,v in a.items())
            if isinstance(a,(list,tuple)):return isinstance(b,list) and len(a)==len(b) and all(same(x,y) for x,y in zip(a,b))
            if isinstance(a,float):return isinstance(b,(int,float)) and isclose(a,b,rel_tol=1e-11,abs_tol=1e-11)
            return a==b
        assert snapshot['programSHA256']==sha(code.encode()) and same(demo_output(module),figure_default(topic,snapshot))
        new[folder/'example.py']=code.encode();new[folder/'example.stdout.txt']=encoded(demo_output(module));new[folder/test.name]=test_bytes
        frozen=['en.mdx','zh.mdx','metadata.json','example.py','example.stdout.txt',test.name]
        new[folder/'sha256.json']=encoded({name:sha(new[folder/name]) for name in frozen})
        containers['topic-guides.json'][topic]={'level':front['level'],'objectives':meta['objectives'],'sources':[s['id'] for s in meta['sources']]}
        containers['aliases.json'][topic]=meta['aliases']
        assets=sorted((ROOT/'public/examples/generative'/topic).glob('*'))
        assert {p.name for p in assets}=={'data.json','en.svg','en-mobile.svg','zh.svg','zh-mobile.svg'}
        containers['reviews.json'][topic]={'topic':topic,'reviewedAt':'2026-09-23','reviewer':'Codex','kind':'ai-technical-check',
            'sourceChecks':[{'source':s['id'],'locator':(SOURCE_LOCATORS.get(topic,{}).get(s['id']) or s['note']['en'])} for s in meta['sources']],
            'checks':CHECKS[topic]+[{'en': 'Four computed SVG variants per topic;8 numeric/geometry tests and6 current responsive cases passed. All three selected current captures directly viewed. Two initial English spacing edits preserved; numeric results unchanged. Actual assets and manuscripts are SHA bound. Full article acceptance recorded separately.', 'zh': '每题四张计算SVG，8数值/几何与6个当前响应式组合通过；三张当前选定图均直接实看，初次两处英文间距修订保留，数值不变，资产与稿件SHA绑定，完整页面验收另记。'}],
            'files':{lang:sha(new[folder/f'{lang}.mdx']) for lang in ('en','zh')},
            'dependencies':{str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in assets}}
    for name,value in containers.items():changed[ROOT/'src/data'/name]=encoded(value)
    source_path=ROOT/'src/data/sources.ts';original=source_path.read_text();rows=[];seen={}
    existing={x['id']:x for x in json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=ROOT,text=True))}
    reused=set()
    for meta in metadata.values():
        for s in meta['sources']:
            if s['id'] in seen:
                assert seen[s['id']]==s,('Conflicting shared source',s['id'])
                continue
            seen[s['id']]=s
            if s['id'] in existing:
                assert existing[s['id']]==s,('Existing source differs',s['id'])
                reused.add(s['id']);continue
            values=[json.dumps(s[k],ensure_ascii=False) if k in s else 'undefined' for k in ('id','title','authors','url','kind','year','accessed','note')]
            rows.append('['+', '.join(values)+'],')
    assert len(rows)==3 and len(seen)==3 and not reused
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
    # Reject existing literal prerequisite entries before generating duplicate keys.
    for topic in TOPICS:
        assert not re.search(r'^\s*(?:'+re.escape(topic)+r'|[\"\']'+re.escape(topic)+r'[\"\'])\s*:', original, re.M), ('Existing relationship requires an explicit merge',topic)
    for path in new:assert not path.exists(),('Refusing overwrite',path)
    return new,changed

def stage_at(stage,new,changed):
    assert not stage.exists(),'A fresh stage directory is required'
    stage.mkdir(parents=True)
    shutil.copytree(ROOT/'src',stage/'src')
    shutil.copytree(ROOT/'docs/batches',stage/'docs/batches')
    (stage/'public').symlink_to(ROOT/'public',target_is_directory=True)
    (stage/'node_modules').symlink_to(ROOT/'node_modules',target_is_directory=True)
    shutil.copyfile(ROOT/'package.json',stage/'package.json')
    shutil.copyfile(ROOT/'requirements-examples.txt',stage/'requirements-examples.txt')
    (stage/'scripts').mkdir();(stage/'tests').mkdir()
    for name in ('validate-content.ts','check-draft-schema.mjs','check-draft-mdx.mjs','check-draft-aliases.mjs','render-world-models-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-literal-mdx.mjs','check-static-object-keys.mjs'):
        shutil.copyfile(ROOT/'scripts'/name,stage/'scripts'/name)
    for p in [ROOT/f'tests/test_{t.replace("-","_")}_ml_articles.py' for t in TOPICS]+[ROOT/'tests/test_world_models_figures.py',ROOT/'tests/computed_figure_checks.py',ROOT/'tests/test_world_models_figure_bindings_ml_articles.py']:
        shutil.copyfile(p,stage/'tests'/p.name)
    shutil.copyfile(ROOT/'tests/world_models_article_support.py',stage/'tests/world_models_article_support.py')
    shutil.copyfile(ROOT/'tests/test_world_models_math_ml_articles.py',stage/'tests/test_world_models_math_ml_articles.py')
    for name in ['checkpoint-015f-drafts.json','manuscripts-015f-initial/all-seeds.json']+[f'program-templates-015f/{t}.py' for t in TOPICS]:
        out=stage/'editorial/pending-015'/name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(PENDING/name,out)
    for path,data in (new|changed).items():
        out=stage/path.relative_to(ROOT);out.parent.mkdir(parents=True,exist_ok=True)
        assert not out.is_symlink(),('Refusing to mutate linked input',out)
        with out.open('wb' if path in changed else 'xb') as f:f.write(data)
    print(f'Staged candidate at {stage}; no production or frozen repository files changed.')

def main():
    parser=argparse.ArgumentParser(description=__doc__);group=parser.add_mutually_exclusive_group()
    group.add_argument('--stage',type=Path);group.add_argument('--apply',action='store_true');args=parser.parse_args()
    new,changed=prepare()
    if args.stage:stage_at(args.stage.resolve(),new,changed)
    elif args.apply:
        acceptance=json.loads((PENDING/'stage-validation-015f.json').read_text())
        assert acceptance['status']=='passed' and acceptance['formalTests']==30
        candidate={str(p.relative_to(ROOT)):sha(b) for p,b in (new|changed).items()}
        assert candidate==acceptance['candidateFiles'],'Stage and intended publication differ'
        for path,digest in acceptance['testDependencies'].items():
            assert sha((ROOT/path).read_bytes())==digest,('Stale test dependency',path)
        for path,data in new.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:f.write(data)
        for path,data in changed.items():path.write_bytes(data)
        print('Registered one topic and three new sources; froze six payloads each. Production acceptance still required.')
    else:print(f'Prepared {len(new)} new files and {len(changed)} updates; no writes. Stage and run formal checks before --apply.')

if __name__=='__main__':main()
