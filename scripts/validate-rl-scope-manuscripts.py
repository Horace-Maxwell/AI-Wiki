"""Run actual 015i MDX programs and independent math/training tests; preserve reports."""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-015'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--report-dir',type=Path,required=True);args=ap.parse_args()
 reportdir=args.report_dir.resolve();assert not reportdir.exists(),'Use fresh report directory';reportdir.mkdir(parents=True)
 settings=json.loads((P/'settings-015i.json').read_text())
 paths={Path(__file__),P/'settings-015i.json',P/'test-rl-scope-015i.py'};assertions=[]
 with tempfile.TemporaryDirectory(prefix='aiwiki-015i-mdx-') as temp:
  base=Path(temp);programs=base/'program-templates-015i';programs.mkdir()
  test=base/'test-rl-scope-015i.py';shutil.copy2(P/test.name,test)
  for topic,spec in settings.items():
   pair=[];metadata=P/'drafts-015i'/topic/'metadata.json';paths.add(metadata)
   fields=('aliases','prerequisites','related','objectives','sources','quiz')
   assert json.loads(metadata.read_text())=={topic:{k:spec[k] for k in fields}}
   template=P/'program-templates-015i'/f'{topic}.py';paths.add(template)
   original=P/'preflight-015i'/f'{topic}-initial.json';paths.add(original)
   for lang in ('zh','en'):
    path=P/'drafts-015i'/topic/(lang+'.mdx');paths.add(path);text=path.read_text()
    front,body=text.split('---\n',2)[1:];meta=json.loads(front)
    assert (meta['topic'],meta['locale'],meta['review'])==(topic,lang,'written')
    assert meta['sources']==[s['id'] for s in spec['sources']]
    assert re.findall(r'<h2 id="([^"]+)">',body)==['intuition','theory','implementation','limitations','exercises','research']
    formulas=re.findall(r'\$\$\n(.*?)\n\$\$',body,re.S);assert len(formulas)==spec['formulas']
    assert len(re.findall(r'^\d\. ',body,re.M))==4
    assert body.count('<strong>答案：</strong>' if lang=='zh' else '<strong>Answer:</strong>')==4
    code=re.findall(r'^```python\n(.*?)\n```',body,re.S|re.M);stdout=re.findall(r'^```json\n(.*?)\n```',body,re.S|re.M)
    assert len(code)==len(stdout)==1
    assert code[0]+'\n'==template.read_text()
    assert json.loads(stdout[0])==json.loads(original.read_text())
    file=programs/(topic+'.py');file.write_text(code[0]+'\n')
    execution=subprocess.run([sys.executable,str(file)],capture_output=True,text=True)
    (reportdir/(topic+'.'+lang+'.stdout.txt')).write_text(execution.stdout+execution.stderr)
    assert execution.returncode==0 and json.loads(execution.stdout)==json.loads(stdout[0]),(topic,lang)
    pair.append((code[0],formulas,re.findall(r'^\[([^\]]+)\]: (.+)$',body,re.M)))
    assertions.append(dict(topic=topic,locale=lang,status='passed',programExecuted=True))
   assert pair[0]==pair[1],(topic,'formula/code/reference mismatch')
  env=dict(os.environ,AIWIKI_015I_SEED_REPORT=str(reportdir/'all-seeds.json'))
  result=subprocess.run([sys.executable,str(test)],capture_output=True,text=True,env=env)
  (reportdir/'tests.txt').write_text(result.stdout+result.stderr)
  assert result.returncode==0 and 'Ran 30 tests' in result.stderr and result.stderr.rstrip().endswith('OK')
 report=dict(status='passed',tests=30,skipped=0,topics=list(settings),articles=6,pairedEquations=21,exercisePairs=12,
 uniqueSources=len({s['id'] for sp in settings.values() for s in sp['sources']}),articleContracts=assertions,
 scope='30 independent math/boundary/training tests run on actual MDX-extracted code; all six article programs executed. Formula/code/reference identity and structure checked, not semantic/source/figure/page approval.',
 files={str(p.relative_to(ROOT)):sha(p) for p in sorted(paths)})
 (reportdir/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print('30 actual-MDX tests; six executed programs; 21 formula pairs; 12 exercise pairs passed.')

if __name__=='__main__':main()
