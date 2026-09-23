"""Bind complete 014g bilingual manuscripts to their actual checks; not publish."""
from pathlib import Path
import hashlib
import json

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    target=P/'checkpoint-014g-drafts.json';assert not target.exists()
    pre=json.loads((P/'checkpoint-014g-preflight.json').read_text())
    revised={'scripts/configure-rl-foundations-drafts.py','editorial/pending-014/settings-014g.json'}
    for name,digest in pre['files'].items():
        path=P/'draft-revisions-014g/scope-and-memory'/name if name in revised else R/name
        assert sha(path)==digest,('Preflight input not preserved',name)
    settings=json.loads((P/'settings-014g.json').read_text())
    report=json.loads((P/'draft-validation-014g-reviewed.json').read_text())
    assert report['status']=='passed' and report['tests']==72 and report['pairedEquations']==38 and report['exercisePairs']==24 and report['uniqueSources']==4
    for name,digest in report['files'].items():assert sha(R/name)==digest,name
    for name in ['draft-schema-014g-reviewed.json','draft-prose-014g-reviewed.json']:
        data=json.loads((P/name).read_text());assert data['status']=='passed'
        key='path' if name.startswith('draft-schema') else 'file'
        for row in data['results']:assert sha(R/row[key])==row['sha256']
    assert '12 files; no implicit executable expressions.' in (P/'draft-literal-014g-reviewed.txt').read_text()
    assert '6 files passed' in (P/'draft-aliases-014g-reviewed.txt').read_text()
    assert (P/'draft-mdx-014g-reviewed.txt').read_text().count('MDX and KaTeX compiled:')==12
    files={Path(__file__),P/'settings-014g.json',P/'source-evidence-014g.md',P/'source-evidence-014g-drafts.md',P/'checkpoint-014g-preflight.json',R/'scripts/configure-rl-foundations-drafts.py',R/'scripts/materialize-paired-equations.py',R/'scripts/assemble-article-drafts.py',R/'scripts/check-draft-group.py',R/'scripts/check-draft-schema.mjs',R/'scripts/check-draft-prose.mjs',R/'scripts/check-draft-mdx.mjs',R/'scripts/check-literal-mdx.mjs',R/'scripts/check-draft-aliases.mjs',R/'scripts/lint-prose.mjs',R/'scripts/validate-tts-vocoders-prototypes.py',R/'src/content.config.ts',R/'src/data/catalogue.txt',R/'package.json',R/'package-lock.json'}
    for folder in ['drafts-014g','draft-revisions-014g','preflight-014g','program-templates-014g']:
        files.update(f for f in (P/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts)
    files.update(f for f in P.glob('draft-*-014g-*') if f.is_file())
    result=dict(status='passed',date='2026-09-23',baseline='a1d6d6ec098511d06cb84fdcb29d8f5b37f5b588',topics=6,articles=12,actualMDXTests=72,pairedEquations=38,exercisePairs=24,newSourceCandidates=3,exactSourceReuses=['rl-draft-2015'],newPublishedTopics=0,newPublishedArticles=0,reviewer='Single AI author; no independent human peer review',scope='Complete bilingual arguments, assumptions, computations, exercises and citations self-checked; actual embedded programs, schema, prose patterns, MDX/KaTeX, literal AST and aliases passed. No computed figures, article browser checks, freeze or publication.',revisions='Explicit evaluation trace-memory clarification and expanded already-read book locator; original inputs preserved, programs/outputs/tests unchanged.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
    with target.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print('12 complete drafts, 38 formula pairs and 72 actual-MDX checks recorded; publication unchanged.')


if __name__=='__main__':main()
