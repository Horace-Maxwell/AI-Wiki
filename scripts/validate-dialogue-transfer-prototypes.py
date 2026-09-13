"""Validate the four original 011e prototypes without changing published content.

Run with the project NumPy Python and a new --output report path. Existing
reports are preserved. This does not validate future MDX, pages or publication.
"""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
PENDING=ROOT/'editorial/pending-011'
PROTOTYPES=PENDING/'preflight-011e'
NAMES=('dialogue','semantic_parsing','multilingual','low_resource')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();out=args.output.resolve()
    if out.exists():raise SystemExit('Choose a new output path; earlier evidence is preserved')
    log=out.with_suffix('.tests.txt')
    if log.exists():raise SystemExit('Test log path already exists')
    out.parent.mkdir(parents=True,exist_ok=True)
    inputs={}
    for name in NAMES:
        for filename in (name+'.py','test_'+name+'.py',name+'.stdout.json'):
            path=PROTOTYPES/filename;inputs[str(path.relative_to(ROOT))]=sha(path)
    for path in (Path(__file__),PROTOTYPES/'DERIVATIONS.md',PENDING/'source-evidence-011e.md',PENDING/'source-downloads-011e.json',PENDING/'github-sources-011e.json',ROOT/'scripts/cache-research-pdfs.py',ROOT/'scripts/cache-github-reading.py'):
        inputs[str(path.relative_to(ROOT))]=sha(path)
    result=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(PROTOTYPES),'-p','test_*.py'],
        cwd=ROOT,text=True,capture_output=True,timeout=120)
    log.write_text(result.stdout+result.stderr)
    report=dict(scope='Four standalone originals only; not MDX or publication acceptance',
        reviewer='Single AI author; not independent human review',
        baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        python=platform.python_version(),numpy=np.__version__,inputs=inputs,
        tests=dict(exitCode=result.returncode,log=str(log.relative_to(ROOT))),examples={})
    if result.returncode or 'Ran 48 tests' not in log.read_text():
        report['status']='failed';out.write_text(json.dumps(report,indent=2)+'\n')
        raise SystemExit('Prototype checks failed; see retained log')
    report['tests']['count']=48
    for name in NAMES:
        run=subprocess.run([sys.executable,str(PROTOTYPES/(name+'.py'))],cwd=ROOT,text=True,capture_output=True,timeout=120)
        saved=json.loads((PROTOTYPES/(name+'.stdout.json')).read_text())
        try:matches=run.returncode==0 and json.loads(run.stdout)==saved
        except json.JSONDecodeError:matches=False
        report['examples'][name]=dict(exitCode=run.returncode,matchesSavedJSON=matches)
        if not matches:
            failure=out.with_suffix('.'+name+'.failure.txt');failure.write_text(run.stdout+run.stderr)
            report['status']='failed';out.write_text(json.dumps(report,indent=2)+'\n')
            raise SystemExit('Saved example differs; inspect failure before replacing anything')
    report['status']='passed'
    out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(status=report['status'],tests=48,programs=4,report=str(out.relative_to(ROOT)))))


if __name__=='__main__':main()
