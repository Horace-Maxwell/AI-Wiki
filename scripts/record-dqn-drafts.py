"""Bind substantive 014j bilingual drafts to unchanged sources and actual checks."""
from pathlib import Path
import hashlib
import json
import subprocess

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-014'
BASE = 'fbf16a90ededd3e7ec1bab18d979151b43dec988'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(path):
    data = json.loads(path.read_text())
    assert data['status'] in ['passed', 'preflight-passed']
    for name, digest in data['files'].items():
        assert sha(R / name) == digest, ('Stale evidence', name)
    return data


def main():
    output = P / 'checkpoint-014j-drafts.json'
    assert not output.exists()
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == BASE
    preflight = verify(P / 'checkpoint-014j-preflight.json')
    algorithms = verify(P / 'manuscripts-014j-reviewed.json')
    contracts = verify(P / 'manuscript-checks-014j-reviewed/report.json')
    arithmetic = verify(P / 'manuscript-math-014j-reviewed.json')
    assert preflight['prototypeTests'] == 30
    assert algorithms['tests'] == 42 and algorithms['pairedEquations'] == 18 and algorithms['exercisePairs'] == 12
    assert contracts['articles'] == 6 and all(c['exitCode'] == 0 for c in contracts['commands'])
    coverage = json.loads((R / 'docs/coverage.json').read_text())['actual']
    assert coverage['bilingualTopics'] == 697 and coverage['articles'] == 1394
    files = {Path(__file__), P / 'settings-014j.json', P / 'checkpoint-014j-preflight.json',
             P / 'source-evidence-014j.md', P / 'source-evidence-014j-drafts.md',
             P / 'manuscripts-014j-initial.json', P / 'manuscripts-014j-initial.txt',
             P / 'manuscripts-014j-reviewed.json', P / 'manuscripts-014j-reviewed.txt',
             P / 'manuscript-math-014j-reviewed.json', R / 'src/content.config.ts',
             R / 'package.json', R / 'package-lock.json'}
    for name in ['check-dqn-manuscript-math.py', 'check-manuscript-contracts.py',
                 'revise-dqn-manuscript-prose.py', 'materialize-paired-equations.py',
                 'assemble-article-drafts.py', 'check-draft-group.py', 'check-draft-schema.mjs',
                 'check-draft-prose.mjs', 'check-draft-mdx.mjs', 'check-literal-mdx.mjs', 'check-draft-aliases.mjs']:
        files.add(R / 'scripts' / name)
    for folder in ['drafts-014j', 'draft-revisions-014j', 'manuscript-checks-014j-initial', 'manuscript-checks-014j-reviewed']:
        files.update(p for p in (P / folder).rglob('*') if p.is_file())
    report = dict(status='passed', date='2026-09-23', baseline=BASE, topics=3, articles=6,
                  actualMDXTests=42, pairedEquations=18, exercisePairs=12, newSourceCandidates=5,
                  newPublishedTopics=0, newPublishedArticles=0,
                  reviewer='Single AI author self-check; not independent human peer review',
                  scope='Complete bilingual claims, assumptions, derivations, examples, answers and references self-checked; actual MDX programs, production schema, prose, KaTeX, literal AST, aliases and independent exact arithmetic passed. No figures, rendered pages, freeze or publication.',
                  revisions='Initial literal AST failed on raw set braces; exact initial nine files retained. Listed states in prose and spaced English words/numbers. No program, formula, metadata, source, numeric value or exercise answer changed.',
                  files={str(p.relative_to(R)): sha(p) for p in sorted(files)})
    with output.open('x') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print('Six complete manuscripts recorded;42 actual-MDX checks and18 paired formulae. Production697/1394 unchanged.')


if __name__ == '__main__':
    main()
