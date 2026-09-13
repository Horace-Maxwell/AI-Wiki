"""Execute five bounded 011g prototypes; preserve old reports and production.

A successful report covers original calculations, not MDX or publication.
"""
from pathlib import Path
import argparse,hashlib,json,platform,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-011';F=P/'preflight-011g'
NAMES=('audio','sampling','stft','mel','mfcc')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    log=F/'tests-final.txt';assert not args.output.exists() and not log.exists(),'Use fresh report paths'
    watched=[p for folder in ('src','public') for p in (ROOT/folder).rglob('*') if p.is_file()];before={str(p.relative_to(ROOT)):sha(p) for p in watched}
    result=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(F),'-p','test_*.py'],capture_output=True,text=True,cwd=ROOT)
    with log.open('x') as out:out.write(result.stdout+result.stderr)
    assert result.returncode==0 and 'Ran 60 tests' in log.read_text() and '\nOK\n' in log.read_text()
    for n in NAMES:
        r=subprocess.run([sys.executable,str(F/(n+'.py'))],capture_output=True,text=True,cwd=ROOT);assert not r.returncode,r.stderr
        assert json.loads(r.stdout)==json.loads((F/(n+'.stdout.json')).read_text()),'Saved deterministic output differs'
    assert before=={str(p.relative_to(ROOT)):sha(p) for p in watched},'Production changed during prototype validation'
    paths=[Path(__file__),F/'DERIVATIONS.md',log,F/'tests-initial.txt',P/'source-evidence-011g.md',P/'research-inputs-011g.json',P/'source-downloads-011g.json',P/'github-inputs-011g.json',P/'github-sources-011g.json',ROOT/'requirements-examples.txt',P/'page-inputs-011g.json',P/'page-downloads-011g.json',P/'page-inputs-011g-implementation.json',P/'page-downloads-011g-implementation.json',ROOT/'scripts/cache-research-pages.py']
    paths += [F/(n+suffix) for n in NAMES for suffix in ('.py','.stdout.json')]+[F/('test_'+n+'.py') for n in NAMES]
    paths += [p for p in (F/'revisions').rglob('*') if p.is_file()]
    for topic in ('audio-signals','sampling-aliasing','stft','mel-spectrograms','mfcc'):
        assert not (P/topic).exists()
        assert not any((ROOT/f'src/content/articles/{l}/{topic}.mdx').exists() for l in ('en','zh'))
    report=dict(status='passed',date='2026-09-13',reviewer='Single AI author',tests=60,prototypes=5,python=platform.python_version(),
                base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),productionUnchangedDuringChecks=True,
                scope='Original bounded prototypes and exact outputs only; no draft, diagram, formal candidate, freeze or article/page acceptance.',
                files={str(p.relative_to(ROOT)):sha(p) for p in paths})
    with args.output.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
    print('60 prototype checks and five deterministic outputs passed; production unchanged.')
if __name__=='__main__':main()
