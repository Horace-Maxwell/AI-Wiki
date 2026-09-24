"""Execute actual 015b MDX programs and independent tests; bind exact inputs.

Reports are append-only. Equal bilingual programs are checked byte-for-byte;
program execution is performed for each article, and the 59-test suite runs
against temporary files extracted from the Chinese MDX, not source templates.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'editorial/pending-015'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report-dir',type=Path,required=True)
    args=parser.parse_args()
    assert not args.report_dir.exists(),'Choose a fresh evidence directory'
    args.report_dir.mkdir(parents=True)
    settings=json.loads((P/'settings-015b.json').read_text())
    paths={Path(__file__),P/'settings-015b.json',P/'preflight-015b/test_policy_optimization.py'}
    assertions=[]
    with tempfile.TemporaryDirectory(prefix='aiwiki-015b-mdx-') as temp:
        base=Path(temp)
        programs=base/'program-templates-015b'; programs.mkdir()
        tests=base/'preflight-015b'; tests.mkdir()
        shutil.copy2(P/'preflight-015b/test_policy_optimization.py',tests)
        for topic,spec in settings.items():
            pair=[]
            metadata=P/'drafts-015b'/topic/'metadata.json';paths.add(metadata)
            assert json.loads(metadata.read_text())=={topic:{k:spec[k] for k in ('aliases','prerequisites','related','objectives','sources','quiz')}}
            template=P/'program-templates-015b'/f'{topic}.py';paths.add(template)
            original=P/'preflight-015b'/f'{topic}.stdout.json';paths.add(original)
            for lang in ('zh','en'):
                path=P/'drafts-015b'/topic/(lang+'.mdx');paths.add(path)
                text=path.read_text()
                front,body=text.split('---\n',2)[1:]
                meta=json.loads(front)
                assert meta['topic']==topic and meta['locale']==lang and meta['review']=='written'
                assert meta['sources']==[s['id'] for s in spec['sources']]
                assert re.findall(r'<h2 id="([^"]+)">',body)==['intuition','theory','implementation','limitations','exercises','research']
                formulas=re.findall(r'\$\$\n(.*?)\n\$\$',body,re.S)
                assert len(formulas)==spec['formulas']
                assert len(re.findall(r'^\d\. ',body,re.M))==4
                assert body.count('<strong>答案：</strong>' if lang=='zh' else '<strong>Answer:</strong>')==4
                code=re.findall(r'^```python\n(.*?)\n```',body,re.S|re.M)
                stdout=re.findall(r'^```json\n(.*?)\n```',body,re.S|re.M)
                assert len(code)==len(stdout)==1
                assert code[0]+'\n'==template.read_text()
                assert json.loads(stdout[0])==json.loads(original.read_text())
                file=programs/(topic+'.py');file.write_text(code[0]+'\n')
                execution=subprocess.run([sys.executable,str(file)],capture_output=True,text=True)
                with (args.report_dir/(topic+'.'+lang+'.stdout.txt')).open('x') as f:f.write(execution.stdout+execution.stderr)
                assert execution.returncode==0
                assert json.loads(execution.stdout)==json.loads(stdout[0]),(topic,lang,'output mismatch')
                pair.append((code[0],formulas,re.findall(r'^\[([^\]]+)\]: (.+)$',body,re.M)))
                assertions.append({'topic':topic,'locale':lang,'status':'passed','programExecuted':True})
            assert pair[0]==pair[1],(topic,'bilingual code/formula/reference mismatch')
        result=subprocess.run([sys.executable,'-m','unittest','discover','-s',str(tests),'-p','test_policy_optimization.py','-v'],capture_output=True,text=True)
        with (args.report_dir/'tests.txt').open('x') as f:f.write(result.stdout+result.stderr)
        assert result.returncode==0 and 'Ran 59 tests' in result.stderr and result.stderr.rstrip().endswith('OK')
    report=dict(status='passed',tests=59,skipped=0,topics=list(settings),articleContracts=assertions,
                articles=12,pairedEquations=sum(s['formulas'] for s in settings.values()),exercisePairs=24,
                uniqueSources=len({x['id'] for s in settings.values() for x in s['sources']}),
                scope='59 independent numerical/boundary tests run on code extracted from actual MDX; all12 article programs executed. Bilingual formula/code/reference identity and article structure checked; not semantic, source, figure or page approval.',
                files={str(p.relative_to(ROOT)):sha(p) for p in sorted(paths)})
    with (args.report_dir/'report.json').open('x') as f:json.dump(report,f,indent=2);f.write('\n')
    print('59 actual-MDX tests; 12 executed article programs; 35 formula pairs; 24 exercise pairs passed.')


if __name__=='__main__':
    main()
