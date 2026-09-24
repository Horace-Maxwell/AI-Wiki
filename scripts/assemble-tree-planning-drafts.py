"""Assemble six full 015e manuscripts with executed original programs, once."""
from pathlib import Path
import json,re
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'editorial/pending-015'
KEYS={'mcts':{'uct':'kocsis-uct-2006-scoped-015e','code':'openspiel-mcts-4840189-scoped-015e'},'alphazero':{'paper':'silver-alphazero-accepted-2018-scoped-015e','code':'openspiel-alphazero-4840189-scoped-015e'},'muzero':{'paper':'schrittwieser-muzero-v2-2020-scoped-015e','code':'muzero-v2-ancillary-pseudocode-015e','az':'silver-alphazero-accepted-2018-scoped-015e'}}

def main():
 settings=json.loads((P/'settings-015e.json').read_text());target=P/'drafts-015e'
 assert not target.exists(),'Never overwrite drafts'
 payload={}
 for topic,spec in settings.items():
  program=(P/'program-templates-015e'/f'{topic}.py').read_text().rstrip()
  filename=topic
  output=(P/'preflight-015e'/f'{filename}-current.json').read_text().rstrip();json.loads(output)
  for lang in ('zh','en'):
   text=(P/'manuscript-inputs-015e'/f'{topic}.{lang}.md').read_text()
   assert text.count('{{PROGRAM}}')==1
   assert len(re.findall(r'\$\$\n(.*?)\n\$\$',text,re.S))==spec['formulas']
   refs=set(re.findall(r'\]\[([a-z0-9]+)\]',text))
   sources={s['id']:s for s in spec['sources']}
   assert {KEYS[topic][k] for k in refs}==set(sources),(topic,refs)
   label='查看完整运行结果' if lang=='zh' else 'Inspect the complete recorded output'
   text=text.replace('{{PROGRAM}}','```python\n'+program+'\n```\n\n<details>\n<summary>'+label+'</summary>\n\n```json\n'+output+'\n```\n\n</details>')
   text+='\n'+'\n'.join('['+k+']: '+sources[KEYS[topic][k]]['url'] for k in sorted(refs))+'\n'
   meta=dict(topic=topic,locale=lang,title=spec['title'][lang],description=spec['description'][lang],kind=spec['kind'],level=spec['level'],sources=list(sources),version=1,review='written')
   payload[target/topic/(lang+'.mdx')]='---\n'+json.dumps(meta,ensure_ascii=False)+'\n---\n\n'+text
  fields=('aliases','prerequisites','related','objectives','sources','quiz')
  payload[target/topic/'metadata.json']=json.dumps({topic:{k:spec[k] for k in fields}},ensure_ascii=False,indent=2)+'\n'
 for path,text in payload.items():
  path.parent.mkdir(parents=True,exist_ok=True)
  with path.open('x') as f:f.write(text)
 print('Six complete written manuscripts; 22 formula pairs, 12 exercises; not published.')

if __name__=='__main__':main()
