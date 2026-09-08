"""Preserve every baseline tracked file; NEXT may only gain a leading entry."""
from pathlib import Path
import hashlib
import json
import os
import subprocess

ROOT = Path(__file__).resolve().parents[3]
BASE = '1cb95b369fbca23f905b30ed7bb6759dfa43dbef'
NEXT = 'editorial/pending-010/NEXT.md'
tree = subprocess.check_output(['git', 'ls-tree', '-rz', '--full-tree', BASE], cwd=ROOT)
checked = 0
recovery = 0
for entry in tree.split(b'\0'):
    if not entry:
        continue
    header, name = entry.split(b'\t', 1)
    mode, kind, expected = header.split()
    assert kind == b'blob', name
    path = os.fsdecode(name)
    file = ROOT / path
    data = os.fsencode(os.readlink(file)) if mode == b'120000' else file.read_bytes()
    if path == NEXT:
        previous = subprocess.check_output(['git', 'show', f'{BASE}:{NEXT}'], cwd=ROOT)
        assert data.endswith(previous), 'Existing NEXT history was modified'
    else:
        actual = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        assert actual == expected.decode(), f'Baseline file changed: {path}'
    checked += 1
    recovery += path.startswith('editorial/recovery-2026-09-07-desktop/payload/')
print(json.dumps({'base': BASE, 'trackedFilesPreserved': checked,
                  'recoveryPayloadFilesPreserved': recovery,
                  'exception': 'NEXT may prepend a new handoff; existing bytes preserved'}))
