"""Verify current 011d integrated draft/figure evidence; never publish or freeze.

Requires the successful 24-case browser report and current draft reports.
Runs the eight numeric figure checks and binds their actual inputs. A fresh
--output is required; human/AI visual inspection remains a separate record.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys

ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011'
TOPICS=('text-summarization','question-answering','reading-comprehension','natural-language-inference')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    log=P/'figures-011d/tests-integrated.txt'
    assert not args.output.exists() and not log.exists(),'Choose fresh outputs and retain previous evidence'
    inputs={Path(__file__),P/'figures-011d/REVIEW.md'};reports=[]
    for topic in TOPICS:
        folder=P/'drafts-011d'/topic;report=folder/'validation-integrated.json';r=json.loads(report.read_text())
        assert r['status']=='passed' and not r['skipped'];inputs.add(report);reports.append(dict(topic=topic,tests=r['tests'],path=str(report.relative_to(ROOT))))
        for name,digest in r['files'].items():
            f=ROOT/name;assert sha(f)==digest,('Stale draft evidence',name);inputs.add(f)
        for f in (ROOT/'public/examples/nlp'/topic).iterdir():
            if f.suffix in ('.svg','.json'):inputs.add(f)
        assert not (P/topic).exists(),'Must validate formal candidates before freezing'
        for lang in ('en','zh'):assert not (ROOT/f'src/content/articles/{lang}/{topic}.mdx').exists()
    assert sum(r['tests'] for r in reports)==66
    insertion=P/'figure-insertion-011d.json';patch=P/'figure-insertion-011d.patch'
    records=json.loads(insertion.read_text());assert records['status']=='passed' and len(records['files'])==8;inputs.update([insertion,patch])
    for name,r in records['files'].items():
        f=ROOT/name;assert sha(f)==r['after'];s=f.read_text();assert s.count(r['block'])==1
        original=subprocess.check_output(['git','show','HEAD:'+name],cwd=ROOT)
        assert s.replace(r['block'],'',1).encode()==original,'Body changed beyond the figure insertion'
        assert hashlib.sha256(original).hexdigest()==r['before']
    for name in ('schema-011d-integrated.json','prose-011d-integrated.json'):
        f=P/name;r=json.loads(f.read_text());assert r['status']=='passed' and len(r['results'])==8;inputs.add(f)
        for row in r['results']:
            path=row.get('path',row.get('file'));assert sha(ROOT/path)==row['sha256']
            if 'passed' in row:assert row['passed']
            if 'findings' in row:assert not row['findings']
    mdx=P/'mdx-011d-integrated.txt';literal=P/'literal-011d-integrated.txt'
    assert mdx.read_text().count('MDX and KaTeX compiled:')==8
    assert literal.read_text().strip()=='Literal-prose MDX: 8 files; no implicit executable expressions.'
    inputs.update([mdx,literal,P/'aliases-011d.txt'])
    browser=P/'figures-011d/browser-final.json';r=json.loads(browser.read_text());assert r['status']=='passed' and len(r['results'])==24 and not r['errors'];inputs.add(browser)
    assert {(x['topic'],x['locale'],x['width']) for x in r['results']}=={(t,l,w) for t in TOPICS for l in ('en','zh') for w in (390,768,1536)}
    assert all(x['status']==200 and not x['clipped'] and x['textCount'] for x in r['results'])
    for f in (P/'figures-011d/screenshots').glob('*.png'):inputs.add(f)
    for topic in TOPICS:
        for suffix in ('','-mobile'):
            current=ROOT/f'public/examples/nlp/{topic}/zh{suffix}.svg'
            previous=P/f'figures-011d/before-english-spacing/{topic}/zh{suffix}.svg'
            assert current.read_bytes()==previous.read_bytes(),'Prior Chinese visual inspection no longer applies'
    for name in ('render-nlp-task-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-nlp-task-figures.mjs','insert-nlp-task-figures.py','check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs'):
        inputs.add(ROOT/'scripts'/name)
    inputs.update([ROOT/'tests/test_nlp_task_figures.py',ROOT/'src/content.config.ts'])
    run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-p','test_nlp_task_figures.py'],cwd=ROOT,text=True,capture_output=True,timeout=60)
    with log.open('x') as out:out.write(run.stdout+run.stderr)
    assert run.returncode==0 and 'Ran 8 tests' in log.read_text() and '\nOK\n' in log.read_text(),'Figure checks failed; preserve log'
    inputs.add(log)
    report=dict(status='passed',scope='Integrated written drafts and isolated figure harness only; formal candidate, freeze and full article-page acceptance pending',
                reviewer='Single AI author; not independent human review',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                topics=4,articles=8,svgFiles=16,numericTests=8,draftTests=66,totalTests=74,browserCases=24,
                reports=reports,bodyBeyondFiguresUnchanged=True,
                files={str(f.relative_to(ROOT)):sha(f) for f in sorted(inputs)})
    with args.output.open('x') as out:json.dump(report,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps(dict(status='passed',totalTests=74,browserCases=24,svgFiles=16)))

if __name__=='__main__':main()
