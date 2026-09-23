"""Record exact 014g research and six prototype outputs, not article acceptance."""
from pathlib import Path
import ast
import hashlib
import json
import platform
import subprocess
import numpy as np

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';C=Path('/private/tmp/aiwiki-rl-foundations-014g')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path,obj):
    with path.open('x') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')


def main():
    target=P/'checkpoint-014g-preflight.json';viewed=P/'viewed-source-pages-014g.json'
    assert not target.exists() and not viewed.exists()
    baseline='9d8697ceeac44efc2910d9e14261b80a31348eb7'
    assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()==baseline
    settings=json.loads((P/'settings-014g.json').read_text());assert len(settings)==6
    old={s['id']:s for s in json.loads(subprocess.check_output(['node','--import','tsx','--input-type=module','-e',"import {sources} from './src/data/sources.ts';console.log(JSON.stringify(sources))"],cwd=R,text=True))}
    sources={};commands=[]
    for topic,row in settings.items():
        assert not (R/f'src/content/articles/en/{topic}.mdx').exists()
        assert len(row['objectives'])>=2 and row['sourceLocators']['rl-draft-2015']
        for source in row['sources']:
            if source['id'] in sources:assert sources[source['id']]==source
            sources[source['id']]=source
            if source['id'] in old:assert old[source['id']]==source
        path=P/f"preflight-014g/{row['module']}.py";ast.parse(path.read_text())
        result=subprocess.run([str(R/'.venv/bin/python'),str(path)],capture_output=True,text=True,check=True)
        assert json.loads(result.stdout)==json.loads(path.with_suffix('.stdout.json').read_text())
        commands.append(dict(program=str(path.relative_to(R)),exitCode=result.returncode,output=str(path.with_suffix('.stdout.json').relative_to(R))))
    assert len(sources)==4 and set(sources)&set(old)=={'rl-draft-2015'}
    log=(P/'preflight-014g/tests-initial.txt').read_text();assert 'Ran 48 tests' in log and log.rstrip().endswith('OK')
    pages=[]
    for pdf,png,page in [('sutton-barto-working-draft','book111',111),('bertsekas-mit2015','mit175',175),('ng-shaping-1999','shaping1',1),('ng-shaping-1999','shaping-03',3),('ng-shaping-1999','shaping-04',4)]:
        pages.append(dict(pdf=str(C/(pdf+'.pdf')),pdfSHA256=sha(C/(pdf+'.pdf')),physicalPage=page,image=str(C/(png+'.png')),imageSHA256=sha(C/(png+'.png'))))
    write(viewed,dict(date='2026-09-23',reviewer='Single AI author',scope='Five source-page images actually viewed; no source image reuse.',pages=pages))
    files={Path(__file__),R/'scripts/build-rl-foundations-prototypes.py',R/'scripts/configure-rl-foundations-drafts.py',P/'settings-014g.json',P/'source-evidence-014g.md',viewed,R/'src/data/catalogue.txt',R/'src/data/sources.ts',R/'requirements-examples.txt'}
    for folder in ['preflight-014g','program-templates-014g','research-inputs-014g']:
        files.update(x for x in (P/folder).rglob('*') if x.is_file() and '__pycache__' not in x.parts)
    for name in ['pdf-downloads-014g.json','pdf-fallback-014g.json','pdf-working-draft-014g.json','github-sources-014g.json']:files.add(P/name)
    write(target,dict(status='preflight-passed',date='2026-09-23',baseline=baseline,python=platform.python_version(),numpy=np.__version__,topicsPlanned=6,originalPrograms=6,prototypeTests=48,newSourceCandidates=3,exactSourceReuses=['rl-draft-2015'],newPublishedTopics=0,newPublishedArticles=0,commands=commands,scope='Scoped readings, original finite-MDP/interaction/return calculations and independent prototype checks. No bilingual manuscripts, MDX, figures, freezing or publication. Working-draft2014–2015 reused exactly; failed2018 retrievals retained.',files={str(x.relative_to(R)):sha(x) for x in sorted(files)}))
    print('Six programs, 48 checks, three new scoped sources and one exact reuse recorded.')


if __name__=='__main__':main()
