"""Execute and bind the current six 014h prototypes and scoped research records."""
from pathlib import Path
import hashlib
import json
import platform
import subprocess
import sys
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014';F=P/'preflight-014h'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,d):
    with p.open('x') as f:json.dump(d,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
    target=P/'checkpoint-014h-preflight.json';assert not target.exists()
    settings=json.loads((P/'settings-014h.json').read_text());commands=[]
    for t,d in settings.items():
        source=F/(d['module']+'.py');r=subprocess.run([sys.executable,str(source)],capture_output=True,text=True,cwd=R)
        assert r.returncode==0,r.stderr
        output=F/(d['module']+'.stdout.json');assert r.stdout==output.read_text(),t
        commands.append(dict(command=[sys.executable,str(source.relative_to(R))],exitCode=0,output=str(output.relative_to(R)),outputSHA256=sha(output)))
    r=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(F),'-p','test_mc_td.py'],cwd=R,capture_output=True,text=True)
    log=F/'tests-reviewed.txt'
    with log.open('x') as f:f.write(r.stdout+r.stderr)
    assert r.returncode==0 and 'Ran 48 tests' in r.stderr and r.stderr.rstrip().endswith('OK')
    commands.append(dict(command=[sys.executable,'-m','unittest','discover','-s',str(F.relative_to(R)),'-p','test_mc_td.py'],exitCode=0,log=str(log.relative_to(R))))
    cache=Path('/private/tmp/aiwiki-mc-td-014h');old=Path('/private/tmp/aiwiki-rl-foundations-014g')
    viewed=[('book183',old/'sutton-barto-working-draft.pdf',183),('control22',cache/'silver-control.pdf',22),('trueonline2',cache/'true-online-2014.pdf',2),('trueonline3',cache/'true-online-2014.pdf',3)]
    write(P/'viewed-source-pages-014h.json',dict(reviewer='Single AI author',pages=[dict(pdf=str(pdf),pdfSHA256=sha(pdf),physicalPage=n,imageSHA256=sha(cache/(stem+'.png')),method='Directly viewed page image; not copied into publication') for stem,pdf,n in viewed]))
    refs=[]
    for name in ['silver-prediction','silver-control','sutton-1988','true-online-2014']:
        refs.append(dict(path=str(cache/(name+'.pdf')),pdfSHA256=sha(cache/(name+'.pdf')),textSHA256=sha(cache/(name+'.txt'))))
    refs.append(dict(path=str(old/'sutton-barto-working-draft.pdf'),pdfSHA256=sha(old/'sutton-barto-working-draft.pdf'),textSHA256=sha(old/'sutton-barto-working-draft.txt'),reuse='Same2014–2015 working draft; new scoped locators in settings.'))
    for repo,commit,read in [('dennybritz--reinforcement-learning','2b832284894a65eccdd82353cc446f68d100676e','README13–38,55–end; no notebooks'),('ShangtongZhang--reinforcement-learning-an-introduction','96bc203617a70eba6b7784a8f876aaf218b2c914','README1–64; no linked figures/code')]:
        p=old/'github'/repo/commit/'README.md';refs.append(dict(path=str(p),sha256=sha(p),commit=commit,read=read))
    write(P/'research-inputs-014h/cache-manifest.json',refs)
    source_ids={s['id'] for d in settings.values() for s in d['sources']};assert len(source_ids)==5
    files={Path(__file__),R/'scripts/build-mc-td-prototypes.py',R/'scripts/configure-mc-td-drafts.py',P/'settings-014h.json',P/'source-evidence-014h.md',P/'viewed-source-pages-014h.json',R/'src/data/catalogue.txt',R/'requirements-examples.txt'}
    for folder in ['preflight-014h','program-templates-014h','prototype-revisions-014h','research-inputs-014h']:
        files.update(p for p in (P/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    write(target,dict(status='passed',date='2026-09-23',baseline='c2ef1ac9b2e8544ba837d535f4fd512125a77305',topics=6,prototypeTests=48,plannedEquationPairs=37,manuscripts=0,newSourceCandidates=4,reusedSources=['rl-draft-2015'],newPublishedTopics=0,newPublishedArticles=0,python=platform.python_version(),reviewer='Single AI author; no independent human review',commands=commands,scope='Scoped primary reading, four viewed source pages, original standalone programs and arithmetic/boundary checks. No manuscripts, figures, formal stage or publication.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)}))
    print('Six prototypes and48 checks bound to current inputs; publication remains686 topics.')
if __name__=='__main__':main()
