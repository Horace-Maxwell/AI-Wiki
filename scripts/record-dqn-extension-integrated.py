"""Bind checked 015a manuscripts, computed figures and actual visual evidence before staging."""
from pathlib import Path
import hashlib
import json

R=Path(__file__).resolve().parents[1]
P=R/'editorial/pending-015'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    out=P/'checkpoint-015a-integrated.json';assert not out.exists()
    reports=[P/'manuscripts-015a-integrated.json',P/'contracts-015a-integrated/report.json',P/'manuscript-math-015a-integrated.json']
    files={Path(__file__)}
    for path in reports:
        data=json.loads(path.read_text());assert data['status']=='passed';files.add(path)
        for name,digest in data['files'].items():assert sha(R/name)==digest,name;files.add(R/name)
    assert json.loads(reports[0].read_text())['tests']==58
    insert=json.loads((P/'figure-insertion-015a.json').read_text())
    previous=json.loads((P/'checkpoint-015a-drafts.json').read_text())
    for name,digest in previous['files'].items():
        if name in insert['files']:
            row=insert['files'][name]
            assert row['before']==digest and sha(R/name)==row['after']
            assert sha(R/row['backup'])==digest
            text=(R/name).read_text();assert text.count(row['block'])==1
            assert hashlib.sha256(text.replace(row['block'],'',1).encode()).hexdigest()==digest
        else:assert sha(R/name)==digest,name
    for name,digest in json.loads((P/'figure-inputs-015a-integrated.json').read_text()).items():
        assert sha(R/name)==digest,name;files.add(R/name)
    browser=json.loads((P/'figure-evidence-015a/report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    assert insert['directlyViewedCurrentCaptures']==8
    observations=json.loads((P/'figure-evidence-015a/observations.json').read_text())
    for row in observations.values():
        for capture in row['screenshots']:assert sha(P/'figure-evidence-015a'/capture['file'])==capture['sha256']
    tests=(P/'figure-tests-015a-reviewed.txt').read_text()
    assert 'Ran 14 tests' in tests and tests.rstrip().endswith('OK')
    files.update(p for p in P.glob('*015a*') if p.is_file())
    for folder in ['drafts-015a','draft-revisions-015a','preflight-015a','program-templates-015a',
                   'research-inputs-015a','figure-evidence-015a','figure-revisions-015a','contracts-015a-integrated']:
        files.update(p for p in (P/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files.update(R/'scripts'/name for name in ['render-dqn-extension-examples.py','refine-dqn-extension-figure-labels.py',
        'integrate-dqn-extension-figures.py','check-dqn-extension-manuscript-math.py','check-figure-group.mjs'])
    report=dict(status='passed',date='2026-09-23',baseline='b36f7757f70b53b0b37a09d5a87637c8b880578b',
                topics=4,articles=8,pairedEquations=25,exercisePairs=16,candidateSources=6,reusedSources=[],
                totalTests=72,actualMDXTests=58,figureTests=14,responsiveCases=24,selectedCurrentCapturesViewed=8,
                newPublishedTopics=0,newPublishedArticles=0,
                scope='Single AI author substantive/visual self-check. Eight integrated manuscripts;16 original SVGs; eight selected current captures actually viewed. Formal candidate, freeze, registration and full-page acceptance pending.',
                files={str(p.relative_to(R)):sha(p) for p in sorted(files)})
    with out.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    print('72 checked tests,24 current responsive cases,8 directly viewed selected captures; ready for formal candidate.')


if __name__=='__main__':main()
