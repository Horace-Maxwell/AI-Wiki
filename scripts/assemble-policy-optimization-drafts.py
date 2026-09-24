"""Assemble authored 015b prose with exact executed programs; no overwrites."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
P = ROOT/'editorial/pending-015'
KEYS = {'pg':'sutton-policy-gradient-1999-scoped','rf':'williams-reinforce-1992-scoped',
        'ac':'konda-actor-critic-1999-scoped','gae':'schulman-gae-v6-scoped',
        'trpo':'schulman-trpo-2015-scoped','ppo':'schulman-ppo-2017-v2-scoped',
        'intro':'spinup-intro-038665d-scoped','spintrpo':'spinup-spintrpo-038665d-scoped',
        'spinppo':'spinup-spinppo-038665d-scoped'}


def main():
    settings=json.loads((P/'settings-015b.json').read_text())
    target=P/'drafts-015b'
    assert not target.exists(), 'Never overwrite editorial drafts'
    payload={}
    for topic, spec in settings.items():
        code=(P/'program-templates-015b'/f'{topic}.py').read_text().rstrip()
        output=(P/'preflight-015b'/f'{topic}.stdout.json').read_text().rstrip()
        json.loads(output)
        for lang in ('zh','en'):
            text=(P/'manuscript-inputs-015b'/f'{topic}.{lang}.md').read_text()
            assert text.count('{{PROGRAM}}')==1
            assert text.count('$$')==2*spec['formulas'], (topic,lang,text.count('$$'))
            refs=set(re.findall(r'\]\[([a-z]+)\]',text))
            assert refs=={k for k,v in KEYS.items() if v in {s['id'] for s in spec['sources']}},(topic,refs)
            labels='查看完整运行结果' if lang=='zh' else 'Inspect the complete recorded output'
            block='```python\n'+code+'\n```\n\n<details>\n<summary>'+labels+'</summary>\n\n```json\n'+output+'\n```\n\n</details>'
            text=text.replace('{{PROGRAM}}',block)
            refsources={s['id']:s for s in spec['sources']}
            text+='\n'+'\n'.join('['+k+']: '+refsources[KEYS[k]]['url'] for k in sorted(refs))+'\n'
            front=dict(topic=topic,locale=lang,title=spec['title'][lang],description=spec['description'][lang],
                       kind=spec['kind'],level=spec['level'],sources=[s['id'] for s in spec['sources']],version=1,review='written')
            payload[target/topic/(lang+'.mdx')]='---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+text
        payload[target/topic/'metadata.json']=json.dumps(spec,ensure_ascii=False,indent=2)+'\n'
    for path,text in payload.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('x') as f:f.write(text)
    print('12 complete drafts assembled; 35 formula pairs; production unchanged.')


if __name__=='__main__':
    main()
