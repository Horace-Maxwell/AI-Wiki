"""Bind a draft group's substantive review and current contract/program evidence.

This is an editorial checkpoint, not a production review promotion. Every supplied
report must bind current input bytes; all output paths must be fresh.
"""
from pathlib import Path
import argparse
import hashlib
import json

R = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['settings', 'drafts', 'algorithm-report', 'contracts', 'review', 'output']:
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--retain', action='append', type=Path, default=[])
    args = parser.parse_args()
    assert not args.output.exists()
    settings = json.loads(args.settings.read_text())
    algorithms = json.loads(args.algorithm_report.read_text())
    contracts = json.loads((args.contracts / 'report.json').read_text())
    assert algorithms['status'] == contracts['status'] == 'passed'
    assert algorithms['skipped'] == 0 and set(settings) == set(algorithms['topics'])
    assert len(contracts['commands']) == 5 and all(c['exitCode'] == 0 for c in contracts['commands'])
    paths = {Path(__file__), args.settings, args.algorithm_report, args.contracts / 'report.json',
             args.review, R / 'docs/coverage.json'}
    for report in [algorithms, contracts]:
        for name, digest in report['files'].items():
            path = R / name
            assert sha(path) == digest, ('Stale evidence', name)
            paths.add(path)
    for topic in settings:
        for lang in ['en', 'zh']:
            assert not (R / f'src/content/articles/{lang}/{topic}.mdx').exists()
            assert str((args.drafts / topic / (lang+'.mdx')).resolve().relative_to(R)) in algorithms['files']
    for folder in [args.drafts, args.contracts] + args.retain:
        assert folder.exists()
        paths.update(p for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts
                     and p.suffix not in {'.pyc', '.pyo'})
    report = dict(status='draft-checkpoint-passed', reviewer='Single AI author self-check; not independent human review',
                  topics=len(settings), articles=algorithms['articles'], tests=algorithms['tests'],
                  pairedEquations=algorithms['pairedEquations'], exercisePairs=algorithms['exercisePairs'],
                  uniqueSources=algorithms['uniqueSources'], newPublishedTopics=0, newPublishedArticles=0,
                  scope='Complete bilingual manuscripts and bound program/contracts/substantive self-check. Figures, formal candidate, freeze, production registration and rendered-page review remain pending.',
                  productionCounts=json.loads((R / 'docs/coverage.json').read_text())['actual'],
                  files={str(p.resolve().relative_to(R)):sha(p) for p in sorted(paths)})
    with args.output.open('x') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps({k:report[k] for k in ['status','topics','articles','tests','pairedEquations','exercisePairs']}))


if __name__ == '__main__':
    main()
