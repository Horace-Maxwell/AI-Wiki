"""One-shot removal of a duplicate DDPM property; preserve every prerequisite edge."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012';A=R/'editorial/corrections/012d-ddpm-prerequisite-registration'
p=R/'src/data/relationships.ts';before=p.read_text();old="  ddpm: ['diffusion-models'],\n"
assert before.count(old)==1 and before.count('"ddpm": ["diffusion-models", "gaussian", "elbo"],')==1
assert not A.exists();A.mkdir(parents=True)
(A/'relationships.ts').write_text(before)
shutil.copy2(P/'publication-evidence-012d/types.txt',A/'types-before.txt')
after=before.replace(old,'',1);p.write_text(after)
(A/'manifest.json').write_text(json.dumps(dict(date='2026-09-20',reason='Candidate content evaluation did not detect duplicate object keys; full TypeScript check found an older DDPM prerequisite key shadowing the new entry. Remove old duplicate key; its diffusion-models edge remains in the new superset.',path=str(p.relative_to(R)),removed=old,before=hashlib.sha256(before.encode()).hexdigest(),after=hashlib.sha256(after.encode()).hexdigest(),articleOrFrozenPayloadChanges=False,stageValidation='Historical pre-correction candidate; final publication is its exact output except this declared relationship-key removal.'),indent=2)+'\n')
print('Removed duplicate DDPM property; kept diffusion-models, gaussian and elbo prerequisites.')
