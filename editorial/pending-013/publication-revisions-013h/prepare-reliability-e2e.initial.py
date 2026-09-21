"""Create complete 013h bilingual browser flows from the checked shared flow once."""
import json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
settings=json.loads((R/'editorial/pending-013/settings-013h.json').read_text())
terms=[('adjudication','裁决'),('saturation','饱和'),('tokenizer','tokenizer'),('latency','延迟'),('contamination','污染'),('calculator','计算器')]
rows=[]
for (topic,spec),(en,zh) in zip(settings.items(),terms):
 metadata=json.dumps({k:spec[k] for k in ['title','description','aliases']},ensure_ascii=False).lower()
 for lang,term in [('en',en),('zh',zh)]:
  assert term.lower() not in metadata
  assert term in (R/f'src/content/articles/{lang}/{topic}.mdx').read_text()
 rows.append(dict(slug=topic,formulas=spec['formulas'],query=spec['aliases'][0],title=spec['title'],answer=spec['quiz']['options'][spec['quiz']['answer']],source=spec['sources'][0]['url'],bodyQuery=dict(en=en,zh=zh)))
base=(R/'tests/e2e/position-models.spec.ts').read_text();marker='\n] as const) {'
assert base.count(marker)==1
tail=base[base.index(marker)+len('\n]'):].replace('Position-models publication','Reliability publication').replace("const artifact = '012h'","const artifact = '013h'")
out="import { test, expect } from '@playwright/test';\n\nfor (const topic of "+json.dumps(rows,ensure_ascii=False,indent=2)+tail
with (R/'tests/e2e/reliability.spec.ts').open('x') as f:f.write(out)
print('Six complete bilingual flows created; body-only search terms checked.')
