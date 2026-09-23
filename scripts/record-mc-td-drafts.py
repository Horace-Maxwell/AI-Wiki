"""Bind the twelve complete bilingual 014h drafts to actual current checks."""
from pathlib import Path
import hashlib
import json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    target=P/'checkpoint-014h-drafts.json';assert not target.exists()
    pre=json.loads((P/'checkpoint-014h-preflight.json').read_text())
    for name,digest in pre['files'].items():assert sha(R/name)==digest,('Preflight input changed',name)
    report=json.loads((P/'draft-validation-014h-reviewed.json').read_text())
    assert report['status']=='passed' and report['tests']==72 and report['pairedEquations']==37 and report['exercisePairs']==24 and report['uniqueSources']==5
    for name,digest in report['files'].items():assert sha(R/name)==digest,name
    for name in ['draft-schema-014h-reviewed.json','draft-prose-014h-reviewed.json']:
        data=json.loads((P/name).read_text());assert data['status']=='passed';key='path' if name.startswith('draft-schema') else 'file'
        for row in data['results']:assert sha(R/row[key])==row['sha256']
    assert '12 files; no implicit executable expressions.' in (P/'draft-literal-014h-reviewed.txt').read_text()
    assert '6 files passed' in (P/'draft-aliases-014h-reviewed.txt').read_text()
    assert (P/'draft-mdx-014h-reviewed.txt').read_text().count('MDX and KaTeX compiled:')==12
    math=(P/'draft-math-014h-reviewed.txt').read_text();assert 'Ran 3 tests' in math and math.rstrip().endswith('OK')
    files={Path(__file__),P/'settings-014h.json',P/'source-evidence-014h.md',P/'source-evidence-014h-drafts.md',P/'checkpoint-014h-preflight.json',R/'scripts/configure-mc-td-drafts.py',R/'scripts/materialize-paired-equations.py',R/'scripts/assemble-article-drafts.py',R/'scripts/check-draft-group.py',R/'scripts/check-draft-schema.mjs',R/'scripts/check-draft-prose.mjs',R/'scripts/check-draft-mdx.mjs',R/'scripts/check-literal-mdx.mjs',R/'scripts/check-draft-aliases.mjs',R/'scripts/lint-prose.mjs',R/'scripts/validate-tts-vocoders-prototypes.py',R/'src/content.config.ts',R/'src/data/catalogue.txt',R/'package.json',R/'package-lock.json'}
    for folder in ['drafts-014h','draft-revisions-014h','preflight-014h','program-templates-014h']:
        files.update(p for p in (P/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    files.update(p for p in P.glob('draft-*-014h-*') if p.is_file())
    data=dict(status='passed',date='2026-09-23',baseline='5ad647b38da84f41446cbc459ff8819ec9c29e9c',topics=6,articles=12,actualMDXTests=72,additionalMathChecks=3,pairedEquations=37,exercisePairs=24,newSourceCandidates=4,exactSourceReuses=['rl-draft-2015'],newPublishedTopics=0,newPublishedArticles=0,reviewer='Single AI author; no independent human peer review',scope='Complete bilingual claims, conditions, examples, answers and references self-checked; actual embedded programs and production schema, prose, MDX/KaTeX, literal AST and aliases passed. Three additional exact arithmetic claim checks. No figures, full-page review, freeze or publication.',revisions='Explicit SARSA discount/epsilon domains and positive-integer n; original draft files and initial results retained. Programs, settings and original tests unchanged.',files={str(p.relative_to(R)):sha(p) for p in sorted(files)})
    with target.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
    print('12 complete drafts,37 formula pairs,72 actual-MDX checks and3 additional math checks recorded; publication unchanged.')
if __name__=='__main__':main()
