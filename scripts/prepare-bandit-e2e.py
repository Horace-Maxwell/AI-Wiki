"""Create five complete bilingual 014i browser flows from the verified shared flow."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
settings = json.loads((R/'editorial/pending-014/settings-014i.json').read_text())
terms = [('disappointing', '失望'), ('counterfactual', '反事实'), ('prefix', '前缀'), ('likelihood', '似然'), ('orthogonal', '正交')]
rows = []
for (topic, spec), (en, zh) in zip(settings.items(), terms):
    metadata = json.dumps({k: spec[k] for k in ['title', 'description', 'aliases']}, ensure_ascii=False).lower()
    for lang, term in [('en', en), ('zh', zh)]:
        assert term.lower() not in metadata
        assert term in (R/f'src/content/articles/{lang}/{topic}.mdx').read_text()
    rows.append(dict(slug=topic, formulas=spec['formulas'], query=spec['aliases'][0], title=spec['title'],
                     answer=spec['quiz']['options'][spec['quiz']['answer']], source=spec['sources'][0]['url'], bodyQuery=dict(en=en, zh=zh)))
base = (R/'tests/e2e/position-models.spec.ts').read_text(); marker = '\n] as const) {'
assert base.count(marker) == 1
tail = base[base.index(marker)+len('\n]'):].replace('Position-models publication', 'Bandit publication').replace("const artifact = '012h'", "const artifact = '014i'")
with (R/'tests/e2e/bandit.spec.ts').open('x') as f:
    f.write("import { test, expect } from '@playwright/test';\n\nfor (const topic of "+json.dumps(rows, ensure_ascii=False, indent=2)+tail)
print('Five bilingual browser flows prepared with body-only search terms.')
