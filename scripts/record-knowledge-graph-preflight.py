"""Preserve exact 014e research/prototype inputs; not a publication gate.

Source-page image hashes record images actually viewed in the authoring session.
Never overwrite prior checkpoints or claim final-MDX/bilingual acceptance.
"""
from pathlib import Path
import ast
import hashlib
import json
import platform
import subprocess
import numpy as np

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'
C = Path('/private/tmp/aiwiki-knowledge-graphs-014e')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    with path.open('x') as f:
        json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')


def main():
    checkpoint = P/'checkpoint-014e-preflight.json'
    viewed = P/'viewed-source-pages-014e.json'
    assert not checkpoint.exists() and not viewed.exists()
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip() == '12e8c10a8753936b8ac561022a4f42c190fe11be'
    settings = json.loads((P/'settings-014e.json').read_text())
    assert len(settings) == 6
    files = {P/'settings-014e.json', P/'source-evidence-014e.md', Path(__file__), R/'scripts/configure-knowledge-graph-drafts.py'}
    sources = {}
    commands = []
    for topic, row in settings.items():
        assert not (R/f'src/content/articles/en/{topic}.mdx').exists()
        for source in row['sources']:
            assert source['accessed'] == '2026-09-23'
            if source['id'] in sources:
                assert sources[source['id']] == source
            sources[source['id']] = source
        program = P/f"preflight-014e/{row['module']}.py"
        ast.parse(program.read_text())
        command = [str(R/'.venv/bin/python'), str(program)]
        actual = subprocess.run(command, capture_output=True, text=True, check=True)
        recorded = program.with_suffix('.stdout.json')
        assert json.loads(actual.stdout) == json.loads(recorded.read_text())
        commands.append(dict(program=str(program.relative_to(R)), exitCode=actual.returncode,
                             identicalParsedOutput=str(recorded.relative_to(R))))
    assert len(sources) == 8
    tests = P/'preflight-014e/tests-initial.txt'
    assert 'Ran 41 tests' in tests.read_text() and tests.read_text().rstrip().endswith('OK')
    pages = []
    for pdf, png, page in [('transe-2013', 'transe-page3', 3), ('distmult-2015-v4', 'distmult-page4', 4), ('complex-2016', 'complex-page4', 4)]:
        pages.append(dict(pdf=str(C/(pdf+'.pdf')), pdfSHA256=digest(C/(pdf+'.pdf')),
                          physicalPage=page, viewedImage=str(C/(png+'.png')), imageSHA256=digest(C/(png+'.png'))))
    write(viewed, dict(date='2026-09-23', reviewer='Single AI author', scope='Three physical method pages directly viewed; no source-image reuse.', pages=pages))
    files.add(viewed)
    for folder in ['preflight-014e', 'research-inputs-014e']:
        files.update(x for x in (P/folder).rglob('*') if x.is_file() and '__pycache__' not in x.parts)
    for name in ['pdf-downloads-014e.json', 'page-downloads-014e.json', 'github-sources-014e.json']:
        files.add(P/name)
    report = dict(status='preflight-passed', baseline='12e8c10a8753936b8ac561022a4f42c190fe11be', date='2026-09-23',
                  python=platform.python_version(), numpy=np.__version__, topicsPlanned=6,
                  candidateSources=8, originalPrograms=6, prototypeTests=41,
                  newPublishedTopics=0, newPublishedArticles=0, commands=commands,
                  checks=['Known graph/provenance counts', 'Independent Cartesian join reference',
                          'Literal terms, blank scope and bag projection', 'Hand-computed TF-IDF cosine',
                          'Candidate omissions and abstention', 'Known raw/filtered ranks and tie conventions',
                          'All-parameter finite differences for TransE, DistMult and ComplEx',
                          'Native complex arithmetic versus real expansion', 'Actual training and symmetric lower bound'],
                  limitations='No bilingual bodies, MDX schema/render checks, figures, final candidate tests or publication. No public benchmark or independent human review. Three cached W3C pages include unread Semantics; only two support new contracts. GitHub scope is selected README/license openings, no source execution or reuse.',
                  files={str(f.relative_to(R)): digest(f) for f in sorted(files)})
    write(checkpoint, report)
    print(json.dumps({k: report[k] for k in ['status', 'originalPrograms', 'prototypeTests', 'candidateSources', 'newPublishedTopics']}))


if __name__ == '__main__':
    main()
