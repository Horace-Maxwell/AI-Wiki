"""Run and preserve 011l prototype evidence without publishing content."""
from pathlib import Path
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import numpy as np

R=Path(__file__).resolve().parents[1]
P=R/'editorial/pending-011'
A=P/'preflight-011l'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(actual,expected,at='root'):
    """Numeric tolerance applies only to floats; no structural coercion."""
    if type(expected) is dict:
        assert type(actual) is dict and actual.keys()==expected.keys(),at
        for key in expected:compare(actual[key],expected[key],at+'.'+key)
    elif type(expected) is list:
        assert type(actual) is list and len(actual)==len(expected),at
        for i,(a,b) in enumerate(zip(actual,expected)):compare(a,b,f'{at}[{i}]')
    elif type(expected) is float:
        assert type(actual) is float and np.isfinite(actual) and np.isfinite(expected),at
        assert np.isclose(actual,expected,atol=1e-11,rtol=1e-11), (at,actual,expected)
    else:assert type(actual) is type(expected) and actual==expected,(at,actual,expected)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();assert not args.output.exists()
    log=A/'tests-checkpoint.txt';assert not log.exists()
    run=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(A),'-p','test_*.py','-v'],cwd=R,capture_output=True,text=True)
    with log.open('x') as out:out.write(run.stdout+run.stderr)
    assert run.returncode==0 and 'Ran 64 tests' in log.read_text() and log.read_text().rstrip().endswith('OK'),str(log)
    outputs=[]
    for name in ['tts','vocoder','wavenet','tacotron']:
        run=subprocess.run([sys.executable,str(A/(name+'.py'))],cwd=R,capture_output=True,text=True)
        assert run.returncode==0,run.stderr
        compare(json.loads(run.stdout),json.loads((A/(name+'.stdout.json')).read_text()),name)
        outputs.append(name)
    # Prove the two code cleanups preserve their stated ordinary behavior.
    compare(json.loads((A/'tts.stdout.json').read_text()),json.loads((A/'revisions/input-bounds/tts.stdout.json').read_text()))
    old=json.loads((A/'revisions/unused-residual/wavenet.stdout.json').read_text())
    old['parameters']['r']=old['parameters']['r'][:2]
    compare(json.loads((A/'wavenet.stdout.json').read_text()),old)
    current=json.loads((R/'docs/coverage.json').read_text())['actual']
    assert current['bilingualTopics']==540 and current['articles']==1080 and current['paperGuides']==0
    for topic in ['text-to-speech','vocoder','wavenet','tacotron']:
        assert not (P/topic).exists()
        for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
    allowed={'scripts/cache-research-pages.py','docs/PROGRESS.md','editorial/pending-011/NEXT.md'}
    changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines()
    assert set(changed)<=allowed,changed
    correction=R/'editorial/tool-corrections/011l-html-cache'
    baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
    assert subprocess.check_output(['git','show',f'{baseline}:scripts/cache-research-pages.py'],cwd=R)==(correction/'cache-research-pages.py').read_bytes()
    assert 'Ran 5 tests' in (correction/'tests-final.txt').read_text() and (correction/'tests-final.txt').read_text().rstrip().endswith('OK')
    names=['source-evidence-011l.md','source-downloads-011l.json','source-downloads-011l-fastspeech.json','page-downloads-011l.json','page-downloads-011l-corrected.json','github-sources-011l.json','github-files-011l.json']
    files=[P/n for n in names]+list((P/'research-inputs').glob('*011l*.json'))
    files += [f for folder in [A,correction] for f in folder.rglob('*') if f.is_file() and '__pycache__' not in str(f)]
    files += [Path(__file__),R/'scripts/cache-research-pages.py',R/'tests/test_research_html_cache.py',R/'docs/coverage.json']
    report=dict(status='passed',scope='Four original bounded prototypes and limited source reading; no drafts, figures, freezing or publication',reviewer='Single AI author, not independent human review',baseline=baseline,python=platform.python_version(),numpy=np.__version__,tests=64,htmlCacheTests=5,reproducedOutputs=outputs,floatComparison=dict(atol=1e-11,rtol=1e-11,integerAndStructure='exact'),productionCounts=current,trackedChanges=changed,files={str(f.relative_to(R)):sha(f) for f in sorted(set(files))})
    with args.output.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
    print(json.dumps(dict(status='passed',tests=64,htmlCacheTests=5,reproducedOutputs=outputs,productionTopics=540)))


if __name__=='__main__':main()
