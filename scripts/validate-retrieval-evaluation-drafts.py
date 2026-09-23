"""Record integrated 014f manuscript checks with immutable inputs and logs."""
from pathlib import Path
import hashlib
import json
import subprocess

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    target=P/'checkpoint-014f-integrated.json';assert not target.exists()
    settings=json.loads((P/'settings-014f.json').read_text())
    paths=[str(P/'drafts-014f'/t/(l+'.mdx')) for t in settings for l in ['en','zh']]
    commands=[
        [str(R/'.venv/bin/python'),'scripts/check-draft-group.py','--settings',str(P/'settings-014f.json'),'--drafts',str(P/'drafts-014f'),'--programs',str(P/'preflight-014f'),'--tests',str(P/'preflight-014f/test_retrieval_evaluation.py'),'--report',str(P/'draft-validation-014f-integrated.json')],
        [str(R/'.venv/bin/python'),'-m','unittest','discover','-s','tests','-p','test_retrieval_evaluation_figures.py'],
        ['node','scripts/check-draft-schema.mjs','--report',str(P/'draft-schema-014f-integrated.json'),*paths],
        ['node','scripts/check-draft-prose.mjs','--report',str(P/'draft-prose-014f-integrated.json'),*paths],
        ['node','scripts/check-draft-mdx.mjs',*paths],
        ['node','scripts/check-literal-mdx.mjs',*paths],
        ['node','scripts/check-draft-aliases.mjs',*[str(P/'drafts-014f'/t/'metadata.json') for t in settings]],
    ]
    logs=[]
    for i,cmd in enumerate(commands):
        log=P/f'integrated-014f-{i}.txt';assert not log.exists()
        result=subprocess.run(cmd,cwd=R,capture_output=True,text=True)
        with log.open('x') as f:f.write(result.stdout+result.stderr)
        logs.append(dict(command=cmd,exitCode=result.returncode,log=str(log.relative_to(R))))
        assert result.returncode==0,log
        print(f'Integrated check {i+1}/{len(commands)} passed',flush=True)
    assert json.loads((P/'draft-validation-014f-integrated.json').read_text())['tests']==27
    assert 'Ran 9 tests' in (P/'integrated-014f-1.txt').read_text()
    viewed=[];cache=Path('/private/tmp/aiwiki-retrieval-evaluation-014f')
    for paper,png,page in [('dcg-report-2002','dcg-page6',6),('iir-eval-chapter','iir-page13',13)]:
        viewed.append(dict(pdf=str(cache/(paper+'.pdf')),pdfSHA256=sha(cache/(paper+'.pdf')),physicalPage=page,imageSHA256=sha(cache/(png+'.png')),method='Directly viewed source-page image; not reused in publication.'))
    with (P/'viewed-source-pages-014f.json').open('x') as f:json.dump(dict(reviewer='Single AI author',pages=viewed),f,indent=2);f.write('\n')
    scripts=['configure-retrieval-evaluation-drafts.py','render-retrieval-evaluation-examples.py','render-knowledge-graph-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','integrate-retrieval-evaluation-figures.py','check-figure-group.mjs','check-draft-group.py','check-draft-schema.mjs','check-draft-prose.mjs','check-draft-mdx.mjs','check-literal-mdx.mjs','check-draft-aliases.mjs','materialize-paired-equations.py','assemble-article-drafts.py','validate-tts-vocoders-prototypes.py','lint-prose.mjs']
    files={Path(__file__),R/'tests/test_retrieval_evaluation_figures.py',R/'tests/computed_figure_checks.py',R/'src/content.config.ts',R/'src/data/catalogue.txt',R/'package-lock.json',R/'requirements-examples.txt'}|{R/'scripts'/x for x in scripts}
    files.update(f for f in P.rglob('*014f*') if f.is_file())
    for folder in ['research-inputs-014f','preflight-014f','drafts-014f','contract-revisions-014f','draft-revisions-014f','figure-revisions-014f','figure-evidence-014f']:
        files.update(f for f in (P/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts)
    for topic in settings:files.update((R/'public/examples/generative'/topic).iterdir())
    report=dict(status='passed',date='2026-09-23',baseline='a1bc2abf95aeee229d699ca408064ccfe0ddb41b',topics=2,articles=4,pairedEquations=11,exercisePairs=8,candidateSources=5,totalTests=36,actualMDXTests=27,figureTests=9,responsiveCases=12,selectedCurrentCapturesViewed=4,newPublishedTopics=0,commands=logs,scope='Single AI self-check, scoped sources, complete bilingual drafts and isolated figures. Not frozen, not full article browser acceptance or whole-site publication.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with target.open('x') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')


if __name__=='__main__':main()
