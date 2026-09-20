"""Check additive publication against a Git baseline and accepted candidate.

Draft changes must be exactly the recorded figure insertion. Policy/production
corrections require a separate verifier; this tool rejects unlisted changes.
"""
from pathlib import Path
import argparse,difflib,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['baseline','pending','group','output']:p.add_argument('--'+k,required=True)
 a=p.parse_args();P=R/a.pending;g=a.group;out=R/a.output;assert not out.exists()
 def old(name):return subprocess.check_output(['git','show',a.baseline+':'+name],cwd=R)
 correction=json.loads((R/'editorial/corrections/012i-bert-selection-heading/manifest.json').read_text())
 for name,item in correction['files'].items():
  assert sha((R/item['original']).read_bytes())==item['before'] and sha((R/name).read_bytes())==item['after'],name
 topics=set(json.loads((P/f'settings-{g}.json').read_text()));inserted=json.loads((P/f'figure-insertion-{g}.json').read_text())['files'];errors=[];objects={};exact=0;recovery=0
 data_json=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json'];data_ts=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts']
 exceptions={'README.md','docs/PROGRESS.md','docs/QA.md','docs/coverage.json',str((P/'NEXT.md').relative_to(R))}
 corrections=json.loads((P/'draft-revisions-012i/learning-objectives/correction.json').read_text())
 assert g=='012i'
 for name,record in corrections['files'].items():
  before=old(name);after=(R/name).read_bytes();archived=(R/record['original']).read_bytes()
  assert sha(before)==sha(archived)==record['before'] and sha(after)==record['after'],name
  b=json.loads(before);c=json.loads(after);assert b.keys()==c.keys()
  for topic,row in b.items():
   current=c[topic];assert current.keys()==row.keys()
   assert len(row['objectives'])==1 and len(current['objectives'])==3 and current['objectives'][:1]==row['objectives']
   assert all(current[k]==v for k,v in row.items() if k!='objectives')
   assert all(x['en'] and x['zh'] for x in current['objectives'])
  exceptions.add(name)
 for name,item in inserted.items():
  text=(R/name).read_text()
  if text.count(item['block'])!=1 or sha(text.replace(item['block'],'',1).encode())!=sha(old(name)):errors.append('Non-figure draft change: '+name)
 for name in data_json:
  before=json.loads(old(name));after=json.loads((R/name).read_text());objects[name]=len(before)
  if any(after.get(k)!=v for k,v in before.items()) or set(after)-set(before)!=topics:errors.append('Nonadditive metadata: '+name)
 for name in data_ts:
  diff=difflib.SequenceMatcher(None,old(name).splitlines(True),(R/name).read_bytes().splitlines(True),autojunk=False)
  if any(tag not in ('equal','insert') for tag,*_ in diff.get_opcodes()):errors.append('Non-insertion data: '+name)
 for item in subprocess.check_output(['git','ls-tree','-rz',a.baseline],cwd=R).split(b'\0'):
  if not item:continue
  header,name=item.split(b'\t',1);name=name.decode()
  if name in exceptions or name in data_json+data_ts or name in inserted:continue
  f=R/name
  if not f.is_file():errors.append('Lost baseline file: '+name);continue
  b=f.read_bytes();oid=header.decode().split()[2]
  if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=oid:errors.append('Changed baseline bytes: '+name)
  exact+=1;recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
 for name in ['docs/QA.md',str((P/'NEXT.md').relative_to(R))]:
  if not (R/name).read_bytes().endswith(old(name)):errors.append('Lost document history: '+name)
 stage=json.loads((P/f'stage-validation-{g}.json').read_text())
 assert stage['status']=='passed'
 for name,h in stage['candidateFiles'].items():
  if sha((R/name).read_bytes())!=h:
   item=correction['files'].get(name)
   if not item or item['before']!=h or sha((R/name).read_bytes())!=item['after']:errors.append('Undocumented candidate mismatch: '+name)
 for t in topics:
  for lang in ['en','zh']:
   draft=(P/f'drafts-{g}/{t}/{lang}.mdx').read_text().split('---\n',2)[2];production=(R/f'src/content/articles/{lang}/{t}.mdx').read_text().split('---\n',2)[2]
   if t=='bert' and lang=='en':
    before,after=correction['files']['src/content/articles/en/bert.mdx']['replacement'];assert draft.count(before)==1;draft=draft.replace(before,after,1)
   if draft!=production:errors.append('Authored body differs outside recorded correction: '+t+'/'+lang)
 report=dict(status='failed' if errors else 'passed',baseline=a.baseline,exactPriorFiles=exact,recoveryPayloads=recovery,unchangedJsonObjects=objects,candidateFiles=len(stage['candidateFiles']),frozenPayloads=6*len(topics),errors=errors,objectiveCorrectionFiles=list(corrections['files']),publishedCorrection='editorial/corrections/012i-bert-selection-heading/manifest.json',scope='Exact baseline files except explicitly verified append-only learning-objective metadata; original metadata equals Git baseline and remains archived. Additive production data, reversible figures and accepted candidate plus the exact preserved BERT English-heading/review delta. Separate logs establish substantive review and page behavior.')
 with out.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
 print(json.dumps(report));assert not errors
if __name__=='__main__':main()
