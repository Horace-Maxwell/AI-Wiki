"""Bind the ten substantive 014i manuscripts to scoped review and real checks."""
from pathlib import Path
import hashlib,json
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target=P/'checkpoint-014i-drafts.json';assert not target.exists()
 pre=json.loads((P/'checkpoint-014i-preflight.json').read_text())
 for n,h in pre['files'].items():assert sha(R/n)==h,('Prototype input changed',n)
 commands=json.loads((P/'draft-commands-014i-reviewed.json').read_text());assert commands['status']=='passed'
 for n,h in commands['files'].items():assert sha(R/n)==h,n
 report=json.loads((P/'draft-validation-014i-reviewed.json').read_text())
 assert report['status']=='passed' and report['tests']==70 and report['pairedEquations']==32 and report['exercisePairs']==20
 for n,h in report['files'].items():assert sha(R/n)==h,n
 math=json.loads((P/'draft-math-014i-reviewed.json').read_text());assert math['status']=='passed'
 files={Path(__file__),P/'checkpoint-014i-preflight.json',P/'settings-014i.json',P/'source-evidence-014i.md',P/'source-evidence-014i-drafts.md',R/'scripts/validate-bandit-manuscripts.py',R/'scripts/check-bandit-manuscript-math.py',R/'scripts/check-draft-group.py',R/'scripts/check-draft-schema.mjs',R/'scripts/check-draft-prose.mjs',R/'scripts/check-draft-mdx.mjs',R/'scripts/check-literal-mdx.mjs',R/'scripts/check-draft-aliases.mjs',R/'scripts/lint-prose.mjs',R/'scripts/materialize-paired-equations.py',R/'scripts/assemble-article-drafts.py',R/'scripts/validate-tts-vocoders-prototypes.py',R/'src/content.config.ts',R/'src/data/catalogue.txt',R/'package.json',R/'package-lock.json'}
 for folder in ['drafts-014i','draft-revisions-014i','preflight-014i','program-templates-014i']:
  files.update(f for f in (P/folder).rglob('*') if f.is_file() and '__pycache__' not in f.parts)
 files.update(f for f in P.glob('draft-*-014i-*') if f.is_file())
 data=dict(status='passed',date='2026-09-23',baseline='6421486a5793fc20b54a12a547b4365002a52676',topics=5,articles=10,actualMDXTests=70,pairedEquations=32,exercisePairs=20,newSourceCandidates=4,exactSourceReuses=['rl-draft-2015'],newPublishedTopics=0,newPublishedArticles=0,reviewer='Single AI author; not independent human peer review',scope='Complete paired claims, assumptions, derivations, examples, answers and references self-checked. Actual MDX programs, production schema, prose, KaTeX, literal AST, aliases and additional exact arithmetic passed. No figures, full-page review, freezing or publication.',revisions='Explicit within-arm IID and across-arm independence in UCB; first versions retained. Formulae, programs, prototype tests, settings and original source evidence unchanged.',files={str(f.relative_to(R)):sha(f) for f in sorted(files)})
 with target.open('x') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
 print('Ten complete drafts,32 formula pairs,70 actual-MDX checks and exact arithmetic recorded; production unchanged.')
if __name__=='__main__':main()
