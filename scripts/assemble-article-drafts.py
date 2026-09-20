"""Assemble an explicit group manifest into fresh bilingual MDX and metadata.

No network, registration or publication. Validate every destination before writing;
never overwrite a manuscript, metadata file or correction.
"""
from pathlib import Path
import argparse,json,re

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--settings',required=True,type=Path);p.add_argument('--drafts',required=True,type=Path);p.add_argument('--programs',required=True,type=Path);a=p.parse_args()
 settings=json.loads(a.settings.read_text());outputs={}
 for topic,data in settings.items():
  assert re.fullmatch(r'[a-z0-9-]+',topic);folder=a.drafts/topic
  meta={k:data[k] for k in ['aliases','prerequisites','related','objectives','sources','quiz']}
  outputs[folder/'metadata.json']=json.dumps({topic:meta},ensure_ascii=False,indent=2)+'\n'
  code=(a.programs/(data['module']+'.py')).read_text().rstrip()
  for lang in ['en','zh']:
   body=(folder/(lang+'.body')).read_text();assert body.count('@@PROGRAM@@')==1
   assert '@@EQ' not in body
   front=dict(topic=topic,locale=lang,title=data['title'][lang],description=data['description'][lang],kind=data.get('kind','concept'),level=data.get('level','advanced'),sources=[s['id'] for s in meta['sources']],version=1,review='written')
   outputs[folder/(lang+'.mdx')]='---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body.replace('@@PROGRAM@@','```python\n'+code+'\n```')
 for path in outputs:assert not path.exists(),('Refusing overwrite',path)
 for path,text in outputs.items():
  with path.open('x') as f:f.write(text)
 print(f'{len(settings)} topics, {2*len(settings)} written drafts assembled; no publication.')
if __name__=='__main__':main()
