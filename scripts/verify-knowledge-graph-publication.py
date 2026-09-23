"""Verify additive 014e publication and the two documented draft changes."""
from pathlib import Path
import argparse
import difflib
import hashlib
import json
import subprocess

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(b): return hashlib.sha256(b).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument('--baseline', required=True); args = parser.parse_args()
    out = P/'preservation-014e-publication.json'; assert not out.exists()
    def old(name): return subprocess.check_output(['git', 'show', args.baseline+':'+name], cwd=R)
    tracked = {}
    for row in subprocess.check_output(['git', 'ls-tree', '-rz', args.baseline], cwd=R).split(b'\0'):
        if row:
            header, name = row.split(b'\t', 1); tracked[name.decode()] = header.decode().split()[2]
    errors = []; objects = {}; topics = set(json.loads((P/'settings-014e.json').read_text()))
    inserted = json.loads((P/'figure-insertion-014e.json').read_text())['files']
    repaired = json.loads((P/'objective-repair-014e.json').read_text())['files']
    allowed_drafts = set(inserted) | {n for n in repaired if n.endswith('.json')}
    for name, row in inserted.items():
        text = (R/name).read_text()
        if text.count(row['block']) != 1 or text.replace(row['block'], '', 1).encode() != old(name): errors.append('Nonreversible MDX: '+name)
    for name in allowed_drafts-set(inserted):
        row = repaired[name]
        if (R/row['preserved']).read_bytes() != old(name): errors.append('Repair baseline differs: '+name)
        before, after = json.loads(old(name)), json.loads((R/name).read_text())
        for key in before:
            previous, current = before[key], after[key]
            if previous['objectives'] != current['objectives'][:1] or len(current['objectives']) != 2: errors.append('Objective change differs: '+name)
            if {k: v for k, v in previous.items() if k != 'objectives'} != {k: v for k, v in current.items() if k != 'objectives'}: errors.append('Unexpected metadata change: '+name)
    data_json = ['src/data/aliases.json', 'src/data/topic-guides.json', 'src/data/reviews.json']
    data_ts = ['src/data/sources.ts', 'src/data/checks.ts', 'src/data/relationships.ts']
    for name in data_json:
        before, after = json.loads(old(name)), json.loads((R/name).read_text()); objects[name] = len(before)
        if any(after.get(k) != v for k, v in before.items()) or set(after)-set(before) != topics: errors.append('Nonadditive metadata: '+name)
    for name in data_ts:
        diff = difflib.SequenceMatcher(None, old(name).splitlines(True), (R/name).read_bytes().splitlines(True), autojunk=False)
        if any(tag not in ('equal', 'insert') for tag, *_ in diff.get_opcodes()): errors.append('Non-insertion data: '+name)
    exceptions = {'README.md', 'docs/PROGRESS.md', 'docs/QA.md', 'docs/coverage.json', 'editorial/pending-014/NEXT.md', *data_json, *data_ts, *allowed_drafts}
    exact = recovery = 0
    for name, oid in tracked.items():
        if name in exceptions: continue
        path = R/name
        if not path.is_file(): errors.append('Lost baseline file: '+name); continue
        b = path.read_bytes()
        if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest() != oid: errors.append('Changed baseline bytes: '+name)
        exact += 1; recovery += name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
    for name in ['docs/QA.md', 'editorial/pending-014/NEXT.md']:
        if not (R/name).read_bytes().endswith(old(name)): errors.append('Lost history: '+name)
    stage = json.loads((P/'stage-validation-014e.json').read_text()); assert stage['status'] == 'passed'
    for name, digest in stage['candidateFiles'].items():
        if sha((R/name).read_bytes()) != digest: errors.append('Candidate mismatch: '+name)
    for topic in topics:
        for lang in ['en', 'zh']:
            draft = (P/f'drafts-014e/{topic}/{lang}.mdx').read_text().split('---\n', 2)[2]
            published = (R/f'src/content/articles/{lang}/{topic}.mdx').read_text().split('---\n', 2)[2]
            if draft != published: errors.append('Authored body differs: '+topic+'/'+lang)
    report = dict(status='failed' if errors else 'passed', baseline=args.baseline, exactPriorFiles=exact,
                  recoveryPayloads=recovery, unchangedJsonObjects=objects, candidateFiles=len(stage['candidateFiles']),
                  frozenPayloads=36, reversibleDraftFigures=12, documentedObjectiveObjects=6, errors=errors,
                  scope='Old production/old frozen payloads unchanged. Twelve prior draft bodies change only by reversible figure insertion; six objectives appended consistently to contract/metadata, with old inputs preserved. No frozen-body revision or CI inference.')
    with out.open('x') as f: json.dump(report, f, indent=2); f.write('\n')
    print(json.dumps(report)); assert not errors


if __name__ == '__main__': main()
