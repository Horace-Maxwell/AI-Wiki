"""Validate 012a prototypes and save bounded, non-publication evidence."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
import numpy as np

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';A=P/'preflight-012a'
spec=importlib.util.spec_from_file_location('comparison',R/'scripts/validate-tts-vocoders-prototypes.py')
comparison=importlib.util.module_from_spec(spec);spec.loader.exec_module(comparison)

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path);args=parser.parse_args()
    assert not args.output.exists();log=A/'tests-checkpoint-reviewed.txt';assert not log.exists()
    run=subprocess.run([sys.executable,str(A/'test_prototypes.py'),'-v'],cwd=R,capture_output=True,text=True)
    with log.open('x') as out:out.write(run.stdout+run.stderr)
    assert run.returncode==0 and 'Ran 64 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
    for name in ['pixelcnn','vae','elbo','reparameterization']:
        run=subprocess.run([sys.executable,str(A/(name+'.py'))],cwd=R,capture_output=True,text=True)
        assert run.returncode==0,run.stderr
        comparison.compare(json.loads(run.stdout),json.loads((A/(name+'.stdout.json')).read_text()),name)
    current=json.loads((R/'docs/coverage.json').read_text())['actual']
    assert current['bilingualTopics']==550 and current['articles']==1100 and current['paperGuides']==0
    for topic in ['pixelcnn','variational-autoencoders','elbo','reparameterization']:
        assert not (P/topic).exists()
        for lang in ['en','zh']:assert not (R/f'src/content/articles/{lang}/{topic}.mdx').exists()
    changed=subprocess.check_output(['git','diff','--name-only','HEAD'],cwd=R,text=True).splitlines()
    assert set(changed)<={'docs/PROGRESS.md','editorial/pending-012/NEXT.md'},changed
    files=[f for f in A.rglob('*') if f.is_file() and '__pycache__' not in str(f)]
    files += list((P/'research-inputs-012a').glob('*.json'))+list(P.glob('*012a*.json'))+[P/'source-evidence-012a.md',Path(__file__),R/'scripts/validate-tts-vocoders-prototypes.py',R/'docs/coverage.json']
    files=[f for f in files if f.resolve()!=args.output.resolve()]
    report=dict(status='passed',scope='Four original bounded prototypes and limited source reading; no drafts, figures, freezing or publication',reviewer='Single AI author, not independent human review',baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),python=platform.python_version(),numpy=np.__version__,tests=64,reproducedOutputs=['pixelcnn','vae','elbo','reparameterization'],floatComparison=dict(atol=1e-11,rtol=1e-11,integerAndStructure='exact'),productionCounts=current,trackedChanges=changed,files={str(f.relative_to(R)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(set(files))})
    with args.output.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
    print(json.dumps(dict(status='passed',tests=64,reproducedOutputs=['pixelcnn','vae','elbo','reparameterization'],productionTopics=550)))

if __name__=='__main__':main()
