"""Record verified 014j figures and integrated manuscripts before staging."""
from pathlib import Path
import hashlib
import json

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    output = P / 'checkpoint-014j-integrated.json'
    assert not output.exists()
    reports = [P / 'manuscripts-014j-integrated.json', P / 'manuscript-checks-014j-integrated/report.json',
               P / 'manuscript-math-014j-integrated.json']
    for path in reports:
        record = json.loads(path.read_text())
        assert record['status'] == 'passed'
        for name, digest in record['files'].items():
            assert sha(R / name) == digest, name
    assert json.loads(reports[0].read_text())['tests'] == 42
    insertion = json.loads((P / 'figure-insertion-014j.json').read_text())
    inputs = json.loads((P / 'figure-inputs-014j-initial.json').read_text())
    for name, digest in inputs.items():
        if name in insertion['files']:
            row = insertion['files'][name]
            assert row['before'] == digest and sha(R / name) == row['after']
            original = (R / name).read_text().replace(row['block'], '', 1)
            assert hashlib.sha256(original.encode()).hexdigest() == digest
        else:
            assert sha(R / name) == digest
    assert insertion['directlyViewedCurrentCaptures'] == 6
    browser = json.loads((P / 'figure-evidence-014j/report.json').read_text())
    assert browser['status'] == 'passed' and len(browser['results']) == 18 and not browser['errors']
    numeric = (P / 'figure-tests-014j-initial.txt').read_text()
    assert 'Ran 11 tests' in numeric and numeric.rstrip().endswith('OK')
    files = {Path(__file__), R / 'tests/test_dqn_figures.py', R / 'tests/computed_figure_checks.py',
             R / 'src/content.config.ts', R / 'src/data/catalogue.txt', R / 'package-lock.json', R / 'requirements-examples.txt'}
    files.update(P.glob('*014j*.json'))
    files.update(P.glob('*014j*.txt'))
    files.update([P / 'source-evidence-014j.md', P / 'source-evidence-014j-drafts.md'])
    for folder in ['drafts-014j', 'draft-revisions-014j', 'preflight-014j', 'program-templates-014j',
                   'research-inputs-014j', 'figure-evidence-014j', 'manuscript-checks-014j-integrated']:
        files.update(p for p in (P / folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    for topic in ['dqn', 'experience-replay', 'target-networks']:
        files.update((R / 'public/examples/generative' / topic).iterdir())
    scripts = ['render-dqn-examples.py', 'integrate-dqn-figures.py', 'check-dqn-manuscript-math.py',
               'check-manuscript-contracts.py', 'check-figure-group.mjs', 'check-draft-group.py',
               'check-draft-schema.mjs', 'check-draft-prose.mjs', 'check-draft-mdx.mjs', 'check-literal-mdx.mjs',
               'check-draft-aliases.mjs', 'lint-prose.mjs', 'validate-tts-vocoders-prototypes.py',
               'render-knowledge-graph-examples.py', 'render-vector-index-examples.py', 'render-finetuning-examples.py',
               'render-training-data-examples.py', 'render-pretraining-examples.py', 'render-position-models-examples.py',
               'render-codecs-metrics-examples.py', 'render-audio-foundations-examples.py',
               'render-language-task-examples.py', 'render-structured-nlp-examples.py']
    files.update(R / 'scripts' / name for name in scripts)
    data = dict(status='passed', date='2026-09-23', baseline='7137aabfb402921e9b1d95a9f0efa108ee996b7d',
                topics=3, articles=6, pairedEquations=18, exercisePairs=12, candidateSources=5, reusedSources=[],
                totalTests=53, actualMDXTests=42, figureTests=11, responsiveCases=18,
                selectedCurrentCapturesViewed=6, newPublishedTopics=0,
                scope='Single AI substantive and visual self-check; integrated manuscripts and isolated figures. No frozen candidate, production registration or full-page acceptance yet.',
                files={str(p.relative_to(R)): sha(p) for p in sorted(files)})
    with output.open('x') as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    print('53 checked tests,18 responsive cases,6 actually viewed captures; ready for formal candidate.')


if __name__ == '__main__':
    main()
