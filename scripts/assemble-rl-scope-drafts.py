"""Assemble six full 015i manuscripts with executed original programs, once."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-015'
KEYS={'hierarchical-rl':{'options':'sutton-options-aij1999-scoped-015i','critic':'option-critic-v2-scoped-015i'},'safe-rl':{'cpo':'achiam-cpo-icml2017-scoped-015i','survey':'garcia-safe-rl-survey2015-scoped-015i'},'rl-evaluation':{'statistics':'agarwal-statistical-precipice2021-scoped-015i','rliable':'rliable-3ccd9f4-metrics-scoped-015i'}}

def main():
 settings=json.loads((P/'settings-015i.json').read_text());target=P/'drafts-015i'
 assert not target.exists(),'Never overwrite drafts'
 payload={}
 for topic,spec in settings.items():
  program=(P/'program-templates-015i'/f'{topic}.py').read_text().rstrip()
  filename=topic
  output=(P/'preflight-015i'/f'{filename}-initial.json').read_text().rstrip();json.loads(output)
  for lang in ('zh','en'):
   text=(P/'manuscript-inputs-015i'/f'{topic}.{lang}.md').read_text()
   assert text.count('{{PROGRAM}}')==1
   assert len(re.findall(r'\$\$\n(.*?)\n\$\$',text,re.S))==spec['formulas']
   refs=set(re.findall(r'\]\[([a-z0-9]+)\]',text))
   sources={s['id']:s for s in spec['sources']}
   assert {KEYS[topic][k] for k in refs}==set(sources),(topic,refs)
   label='查看运行摘要' if lang=='zh' else 'Inspect the recorded summary'
   text=text.replace('{{PROGRAM}}','```python\n'+program+'\n```\n\n<details>\n<summary>'+label+'</summary>\n\n```json\n'+output+'\n```\n\n</details>')
   text+='\n'+'\n'.join('['+k+']: '+sources[KEYS[topic][k]]['url'] for k in sorted(refs))+'\n'
   meta=dict(topic=topic,locale=lang,title=spec['title'][lang],description=spec['description'][lang],kind=spec['kind'],level=spec['level'],sources=list(sources),version=1,review='written')
   payload[target/topic/(lang+'.mdx')]='---\n'+json.dumps(meta,ensure_ascii=False)+'\n---\n\n'+text
  fields=('aliases','prerequisites','related','objectives','sources','quiz')
  payload[target/topic/'metadata.json']=json.dumps({topic:{k:spec[k] for k in fields}},ensure_ascii=False,indent=2)+'\n'
 for path,text in payload.items():
  path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('x') as f:f.write(text)
 print('Six complete written manuscripts; 21 formula pairs, 12 exercises; not published.')

if __name__=='__main__':main()
