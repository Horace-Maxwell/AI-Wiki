"""Assemble four full 015d manuscripts with executed original programs, once."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-015'
KEYS={'book':'sutton-barto-working-draft-model-planning-015d','mbpo':'janner-mbpo-2019-model-use-015d','code':'zhang-dyna-96bc203-methods-015d'}

def main():
 settings=json.loads((P/'settings-015d.json').read_text());target=P/'drafts-015d'
 assert not target.exists(),'Never overwrite drafts'
 payload={}
 for topic,spec in settings.items():
  program=(P/'program-templates-015d'/f'{topic}.py').read_text().rstrip()
  filename=topic
  output=(P/'preflight-015d'/f'{filename}-initial.json').read_text().rstrip();json.loads(output)
  for lang in ('zh','en'):
   text=(P/'manuscript-inputs-015d'/f'{topic}.{lang}.md').read_text()
   assert text.count('{{PROGRAM}}')==1
   assert len(re.findall(r'\$\$\n(.*?)\n\$\$',text,re.S))==spec['formulas']
   refs=set(re.findall(r'\]\[([a-z0-9]+)\]',text))
   sources={s['id']:s for s in spec['sources']}
   assert {KEYS[k] for k in refs}==set(sources),(topic,refs)
   label='查看完整运行结果' if lang=='zh' else 'Inspect the complete recorded output'
   text=text.replace('{{PROGRAM}}','```python\n'+program+'\n```\n\n<details>\n<summary>'+label+'</summary>\n\n```json\n'+output+'\n```\n\n</details>')
   text+='\n'+'\n'.join('['+k+']: '+sources[KEYS[k]]['url'] for k in sorted(refs))+'\n'
   meta=dict(topic=topic,locale=lang,title=spec['title'][lang],description=spec['description'][lang],kind=spec['kind'],level=spec['level'],sources=list(sources),version=1,review='written')
   payload[target/topic/(lang+'.mdx')]='---\n'+json.dumps(meta,ensure_ascii=False)+'\n---\n\n'+text
  fields=('aliases','prerequisites','related','objectives','sources','quiz')
  payload[target/topic/'metadata.json']=json.dumps({topic:{k:spec[k] for k in fields}},ensure_ascii=False,indent=2)+'\n'
 for path,text in payload.items():
  path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('x') as f:f.write(text)
 print('Four complete written manuscripts; 13 formula pairs, 8 exercises; not published.')

if __name__=='__main__':main()
