"""Verify current 012d integrated draft/figure evidence; never publish or freeze.

Requires the successful 24-case browser report and current draft reports.
Runs the fifteen numeric figure checks and binds their actual inputs. A fresh
--output is required; human/AI visual inspection remains a separate record.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys

ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-012'
TOPICS=('ddpm','ddim','score-matching','score-sde')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    log=P/'figure-evidence-012d/tests-integrated.txt'
    assert not args.output.exists() and not log.exists(),'Choose fresh outputs and retain previous evidence'
    inputs={Path(__file__),P/'source-evidence-012d-figures.md',P/'source-evidence-012d-integrated.md'};reports=[]
    for topic in TOPICS:
        folder=P/'drafts-012d'/topic;report=folder/'validation-integrated.json';r=json.loads(report.read_text())
        assert r['status']=='passed' and not r['skipped'];inputs.add(report);reports.append(dict(topic=topic,tests=r['tests'],path=str(report.relative_to(ROOT))))
        for name,digest in r['files'].items():
            f=ROOT/name;assert sha(f)==digest,('Stale draft evidence',name);inputs.add(f)
        for f in (ROOT/'public/examples/generative'/topic).iterdir():
            if f.suffix in ('.svg','.json'):inputs.add(f)
        assert not (P/topic).exists(),'Must validate formal candidates before freezing'
        for lang in ('en','zh'):assert not (ROOT/f'src/content/articles/{lang}/{topic}.mdx').exists()
    assert sum(r['tests'] for r in reports)==68
    insertion=P/'figure-insertion-012d.json';patch=P/'figure-insertion-012d.patch'
    records=json.loads(insertion.read_text());assert records['status']=='passed' and len(records['files'])==8;inputs.update([insertion,patch])
    for name,r in records['files'].items():
        f=ROOT/name;assert sha(f)==r['after'];s=f.read_text();assert s.count(r['block'])==1
        original=s.replace(r['block'],'',1).encode()
        prior=json.loads((P/'checkpoint-012d-drafts.json').read_text())
        assert hashlib.sha256(original).hexdigest()==prior['files'][name]
        assert s.replace(r['block'],'',1).encode()==original,'Body changed beyond the figure insertion'
        assert hashlib.sha256(original).hexdigest()==r['before']
    for name in ('schema-012d-integrated.json','prose-012d-integrated.json'):
        f=P/name;r=json.loads(f.read_text());assert r['status']=='passed' and len(r['results'])==8;inputs.add(f)
        for row in r['results']:
            path=row.get('path',row.get('file'));assert sha(ROOT/path)==row['sha256']
            if 'passed' in row:assert row['passed']
            if 'findings' in row:assert not row['findings']
    mdx=P/'mdx-012d-integrated.txt';literal=P/'literal-012d-integrated.txt'
    assert mdx.read_text().count('MDX and KaTeX compiled:')==8
    assert literal.read_text().strip()=='Literal-prose MDX: 8 files; no implicit executable expressions.'
    inputs.update([mdx,literal,P/'aliases-012d-initial.txt'])
    browser=P/'figure-evidence-012d/report.json';r=json.loads(browser.read_text());assert r['status']=='passed' and len(r['results'])==24 and not r['errors'];inputs.add(browser)
    assert {(x['topic'],x['locale'],x['width']) for x in r['results']}=={(t,l,w) for t in TOPICS for l in ('en','zh') for w in (390,768,1536)}
    assert all(x['status']==200 and not x['clipped'] and x['textCount'] for x in r['results'])
    for f in (P/'figure-evidence-012d').glob('*.png'):inputs.add(f)
    for name in ('render-diffusion-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-diffusion-figures.mjs','insert-diffusion-figures.py','check-draft-schema.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-prose.mjs','check-draft-aliases.mjs','lint-prose.mjs'):
        inputs.add(ROOT/'scripts'/name)
    inputs.update([ROOT/'tests/test_diffusion_figures.py',ROOT/'src/content.config.ts'])
    run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-p','test_diffusion_figures.py'],cwd=ROOT,text=True,capture_output=True,timeout=60)
    with log.open('x') as out:out.write(run.stdout+run.stderr)
    assert run.returncode==0 and 'Ran 15 tests' in log.read_text() and '\nOK\n' in log.read_text(),'Figure checks failed; preserve log'
    inputs.add(log)
    report=dict(status='passed',scope='Integrated written drafts and isolated figure harness only; formal candidate, freeze and full article-page acceptance pending',
                reviewer='Single AI author; not independent human review',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                topics=4,articles=8,svgFiles=16,numericTests=15,draftTests=68,totalTests=83,browserCases=24,
                reports=reports,bodyBeyondFiguresUnchanged=True,
                files={str(f.relative_to(ROOT)):sha(f) for f in sorted(inputs)})
    with args.output.open('x') as out:json.dump(report,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps(dict(status='passed',totalTests=83,browserCases=24,svgFiles=16)))

if __name__=='__main__':main()
