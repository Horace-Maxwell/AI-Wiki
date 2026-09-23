"""Record integrated 014h manuscript checks with immutable inputs and logs."""
from pathlib import Path
import hashlib
import json
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    target=P/'checkpoint-014h-integrated.json';assert not target.exists()
    settings=json.loads((P/'settings-014h.json').read_text())
    paths=[str(P/'drafts-014h'/t/(l+'.mdx')) for t in settings for l in ['en','zh']]
    commands=[
        [str(R/'.venv/bin/python'),'scripts/check-draft-group.py','--settings',str(P/'settings-014h.json'),'--drafts',str(P/'drafts-014h'),'--programs',str(P/'preflight-014h'),'--tests',str(P/'preflight-014h/test_mc_td.py'),'--report',str(P/'draft-validation-014h-integrated.json')],
        [str(R/'.venv/bin/python'),'-m','unittest','discover','-s','tests','-p','test_mc_td_figures.py'],
        [str(R/'.venv/bin/python'),str(P/'preflight-014h/test_math_claims.py')],
        ['node','scripts/check-draft-schema.mjs','--report',str(P/'draft-schema-014h-integrated.json'),*paths],
        ['node','scripts/check-draft-prose.mjs','--report',str(P/'draft-prose-014h-integrated.json'),*paths],
        ['node','scripts/check-draft-mdx.mjs',*paths],
        ['node','scripts/check-literal-mdx.mjs',*paths],
        ['node','scripts/check-draft-aliases.mjs',*[str(P/'drafts-014h'/t/'metadata.json') for t in settings]],
    ]
    logs=[]
    for i,cmd in enumerate(commands):
        log=P/f'integrated-014h-{i}.txt';assert not log.exists()
        result=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
        with log.open('x') as f:f.write(result.stdout+result.stderr)
        logs.append(dict(command=cmd,exitCode=result.returncode,log=str(log.relative_to(R))))
        assert result.returncode==0,log
        print(f'Integrated check {i+1}/{len(commands)} passed',flush=True)
    assert json.loads((P/'draft-validation-014h-integrated.json').read_text())['tests']==72
    assert 'Ran 12 tests' in (P/'integrated-014h-1.txt').read_text()
    assert 'Ran 3 tests' in (P/'integrated-014h-2.txt').read_text()
    scripts=['configure-mc-td-drafts.py','render-mc-td-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','integrate-mc-td-figures.py','check-figure-group.mjs','check-draft-group.py','check-draft-schema.mjs','check-draft-prose.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-aliases.mjs','materialize-paired-equations.py','assemble-article-drafts.py','validate-tts-vocoders-prototypes.py','lint-prose.mjs']
    files={Path(__file__),R/'tests/test_mc_td_figures.py',R/'tests/computed_figure_checks.py',R/'src/content.config.ts',R/'src/data/catalogue.txt',R/'package-lock.json',R/'requirements-examples.txt'}|{R/'scripts'/x for x in scripts}
    files.update(f for f in P.rglob('*014h*') if f.is_file())
    for folder in ['research-inputs-014h','preflight-014h','drafts-014h','draft-revisions-014h','figure-revisions-014h','program-templates-014h','figure-evidence-014h-initial','figure-evidence-014h']:
        files.update(f for f in (P/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts)
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    report=dict(status='passed',date='2026-09-23',baseline='e42501562ad4daa5e60f8ab17da461b892a42bc3',topics=6,articles=12,pairedEquations=37,exercisePairs=24,candidateSources=4,reusedSources=['rl-draft-2015'],totalTests=87,mathClaimTests=3,actualMDXTests=72,figureTests=12,responsiveCases=36,selectedCurrentCapturesViewed=12,newPublishedTopics=0,commands=logs,scope='Single AI self-check, scoped sources, complete bilingual drafts and isolated figures. Not frozen, not full article browser acceptance or whole-site publication.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with target.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')


if __name__=='__main__':main()
