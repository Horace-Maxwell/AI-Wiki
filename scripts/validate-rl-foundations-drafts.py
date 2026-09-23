"""Record integrated 014g manuscript checks with immutable inputs and logs."""
from pathlib import Path
import hashlib
import json
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    target=P/'checkpoint-014g-integrated.json';assert not target.exists()
    settings=json.loads((P/'settings-014g.json').read_text())
    paths=[str(P/'drafts-014g'/t/(l+'.mdx')) for t in settings for l in ['en','zh']]
    commands=[
        [str(R/'.venv/bin/python'),'scripts/check-draft-group.py','--settings',str(P/'settings-014g.json'),'--drafts',str(P/'drafts-014g'),'--programs',str(P/'preflight-014g'),'--tests',str(P/'preflight-014g/test_rl_foundations.py'),'--report',str(P/'draft-validation-014g-integrated.json')],
        [str(R/'.venv/bin/python'),'-m','unittest','discover','-s','tests','-p','test_rl_foundations_figures.py'],
        ['node','scripts/check-draft-schema.mjs','--report',str(P/'draft-schema-014g-integrated.json'),*paths],
        ['node','scripts/check-draft-prose.mjs','--report',str(P/'draft-prose-014g-integrated.json'),*paths],
        ['node','scripts/check-draft-mdx.mjs',*paths],
        ['node','scripts/check-literal-mdx.mjs',*paths],
        ['node','scripts/check-draft-aliases.mjs',*[str(P/'drafts-014g'/t/'metadata.json') for t in settings]],
    ]
    logs=[]
    for i,cmd in enumerate(commands):
        log=P/f'integrated-014g-{i}.txt';assert not log.exists()
        result=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
        with log.open('x') as f:f.write(result.stdout+result.stderr)
        logs.append(dict(command=cmd,exitCode=result.returncode,log=str(log.relative_to(R))))
        assert result.returncode==0,log
        print(f'Integrated check {i+1}/{len(commands)} passed',flush=True)
    assert json.loads((P/'draft-validation-014g-integrated.json').read_text())['tests']==72
    assert 'Ran 12 tests' in (P/'integrated-014g-1.txt').read_text()
    scripts=['configure-rl-foundations-drafts.py','render-rl-foundations-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','integrate-rl-foundations-figures.py','check-figure-group.mjs','check-draft-group.py','check-draft-schema.mjs','check-draft-prose.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-aliases.mjs','materialize-paired-equations.py','assemble-article-drafts.py','validate-tts-vocoders-prototypes.py','lint-prose.mjs']
    files={Path(__file__),R/'tests/test_rl_foundations_figures.py',R/'tests/computed_figure_checks.py',R/'src/content.config.ts',R/'src/data/catalogue.txt',R/'package-lock.json',R/'requirements-examples.txt'}|{R/'scripts'/x for x in scripts}
    files.update(f for f in P.rglob('*014g*') if f.is_file())
    for folder in ['research-inputs-014g','preflight-014g','drafts-014g','draft-revisions-014g','figure-revisions-014g','program-templates-014g','figure-evidence-014g-initial','figure-evidence-014g']:
        files.update(f for f in (P/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts)
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    report=dict(status='passed',date='2026-09-23',baseline='20c363f237dd711e2afe6a60dc61680beb228cd7',topics=6,articles=12,pairedEquations=38,exercisePairs=24,candidateSources=3,reusedSources=['rl-draft-2015'],totalTests=84,actualMDXTests=72,figureTests=12,responsiveCases=36,selectedCurrentCapturesViewed=12,newPublishedTopics=0,commands=logs,scope='Single AI self-check, scoped sources, complete bilingual drafts and isolated figures. Not frozen, not full article browser acceptance or whole-site publication.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with target.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')


if __name__=='__main__':main()
