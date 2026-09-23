"""Run schema/prose/MDX/alias checks on an explicit manuscript group.

Reuse an input-bound actual-program report only when every recorded SHA still
matches. Create a fresh report directory; never overwrite prior evidence. This
does not replace bilingual, factual, mathematical or rendered-page review.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import hashlib
import json
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['settings', 'drafts', 'algorithm-report', 'report-dir']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    assert not args.report_dir.exists(), 'Use a new report directory'
    algorithms = json.loads(args.algorithm_report.read_text())
    assert algorithms['status'] == 'passed' and algorithms.get('skipped', 0) == 0
    for name, digest in algorithms['files'].items():
        assert sha(ROOT / name) == digest, ('Stale algorithm evidence', name)
    settings = json.loads(args.settings.read_text())
    assert set(settings) == set(algorithms['topics'])
    paths = [args.drafts / t / (lang + '.mdx') for t in settings for lang in ['en', 'zh']]
    metadata = [args.drafts / t / 'metadata.json' for t in settings]
    assert all(str(p.resolve().relative_to(ROOT)) in algorithms['files'] for p in paths + metadata)
    assert str(args.settings.resolve().relative_to(ROOT)) in algorithms['files']
    args.report_dir.mkdir(parents=True)
    commands = [
        ('schema', ['node', 'scripts/check-draft-schema.mjs', '--report', str(args.report_dir / 'schema.json'), *map(str, paths)]),
        ('prose', ['node', 'scripts/check-draft-prose.mjs', '--report', str(args.report_dir / 'prose.json'), *map(str, paths)]),
        ('mdx', ['node', 'scripts/check-draft-mdx.mjs', *map(str, paths)]),
        ('literal', ['node', 'scripts/check-literal-mdx.mjs', *map(str, paths)]),
        ('aliases', ['node', 'scripts/check-draft-aliases.mjs', *map(str, metadata)]),
    ]

    def run(item):
        name, cmd = item
        result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        log = args.report_dir / (name + '.txt')
        with log.open('x') as f:
            f.write(result.stdout + result.stderr)
        return dict(check=name, command=cmd, exitCode=result.returncode,
                    log=str(log.resolve().relative_to(ROOT)))

    # Independent, read-only compilers; no Astro check/build or shared output cache.
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(run, commands))
    files = set(paths + metadata + [args.settings, args.algorithm_report, Path(__file__)])
    files.update(ROOT / cmd[1] for _, cmd in commands)
    files.update(ROOT / name for name in ['src/content.config.ts', 'src/data/aliases.json',
                                        'scripts/lint-prose.mjs', 'package.json', 'package-lock.json'])
    files = {p.resolve() for p in files}
    report = dict(status='passed' if all(r['exitCode'] == 0 for r in results) else 'failed',
                  actualProgramTests=algorithms['tests'], articles=len(paths), commands=results,
                  scope='Production schema, prose scan, MDX/KaTeX, literal AST and registered alias candidates. Existing input-bound program checks reused; not substantive or visual review.',
                  files={str(p.relative_to(ROOT)): sha(p) for p in sorted(files)})
    with (args.report_dir / 'report.json').open('x') as f:
        json.dump(report, f, indent=2)
        f.write('\n')
    print(json.dumps({r['check']: r['exitCode'] for r in results}))
    raise SystemExit(report['status'] != 'passed')


if __name__ == '__main__':
    main()
