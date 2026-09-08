"""Offline Unicode normalization checks against an explicitly supplied official file.

Tests the original article program's unicode_form wrapper, not its extra case or
whitespace policy. Keeps downloaded data outside the repo and records its hash.
No network or upstream executable code. Reports require a fresh output path.
"""
from pathlib import Path
import argparse, hashlib, json, re, sys, time, types, unicodedata

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('data', type=Path)
parser.add_argument('--program', type=Path, default=ROOT/'editorial/pending-010/preflight-010y/text_normalization.py')
parser.add_argument('--report', type=Path, required=True)
args = parser.parse_args()
program = args.program.resolve()
if not program.is_relative_to(ROOT): raise ValueError('Reviewable repository program required')
if args.report.exists(): raise ValueError('Preserve the previous report; choose a fresh path')
raw = args.data.read_bytes(); text = raw.decode('utf-8')
version = re.search(r'^# NormalizationTest-([0-9.]+)\.txt', text).group(1)
if version != unicodedata.unidata_version: raise ValueError('Conformance data and interpreter Unicode versions differ')
code = program.read_text()
if program.suffix == '.mdx':
    blocks = re.findall(r'```python\n(.*?)\n```', code, re.S)
    if len(blocks) != 1: raise ValueError('Expected one complete article program')
    code = blocks[0] + '\n'
module = types.ModuleType('normalization_conformance_target')
exec(compile(code, str(program), 'exec'), module.__dict__)
started = time.perf_counter(); rows = 0; checks = 0; assigned = 0; part = None; part_one = set()
for line_number, line in enumerate(text.splitlines(), 1):
    body = line.split('#', 1)[0].strip()
    if not body: continue
    if body.startswith('@Part'): part = body.split()[0]; continue
    fields = body.split(';')
    if len(fields) != 6 or fields[-1].strip(): raise ValueError(('Unexpected data format', line_number))
    columns = [''.join(chr(int(point, 16)) for point in field.split()) for field in fields[:5]]
    if part == '@Part1':
        if len(columns[0]) != 1: raise ValueError('Part1 must enumerate individual characters')
        part_one.add(ord(columns[0]))
    for form, targets in [('NFC', [1,1,1,3,3]), ('NFD', [2,2,2,4,4]), ('NFKC', [3]*5), ('NFKD', [4]*5)]:
        for column, target in enumerate(targets):
            actual = module.unicode_form(columns[column], form)
            if actual != columns[target]: raise AssertionError((line_number, form, column, repr(actual), repr(columns[target])))
            checks += 1
    rows += 1
for point in range(0x110000):
    char = chr(point)
    if point in part_one or unicodedata.category(char) in ['Cn', 'Cs']: continue
    assigned += 1
    for form in ['NFC', 'NFD', 'NFKC', 'NFKD']:
        if module.unicode_form(char, form) != char: raise AssertionError(('Unlisted assigned scalar', point, form))
        checks += 1
report = {'status': 'passed', 'unicodeVersion': version, 'python': sys.version.split()[0],
          'rows': rows, 'partOneScalars': len(part_one), 'otherAssignedScalars': assigned, 'normalizationEqualities': checks,
          'seconds': time.perf_counter()-started, 'dataPath': str(args.data), 'dataSHA256': hashlib.sha256(raw).hexdigest(),
          'program': str(program.relative_to(ROOT)), 'programSHA256': hashlib.sha256(code.encode()).hexdigest(),
          'checkerSHA256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
          'scope': 'All five-column file invariants and identity for assigned scalar values absent from Part1. Surrogates and unassigned values excluded from the latter scan. Core unicode_form only; no extra-policy, Unicode17, arbitrary-sequence proof or third-party certification.'}
with args.report.open('x') as output: json.dump(report, output, indent=2); output.write('\n')
print(json.dumps({key: report[key] for key in ['status', 'unicodeVersion', 'rows', 'partOneScalars', 'otherAssignedScalars', 'normalizationEqualities', 'seconds']}))
