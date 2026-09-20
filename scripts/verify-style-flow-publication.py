"""Verify prior blobs, inserted draft figures and exact accepted 012c publication."""
from pathlib import Path
import difflib, hashlib, json, subprocess
R=Path(__file__).resolve().parents[1]; P=R/'editorial/pending-012'
BASE='48ea7804e38a9a9de61ca1ecf055bbad057dc010'
TOPICS=['normalizing-flows','realnvp','stylegan']
JSON=['src/data/aliases.json','src/data/topic-guides.json','src/data/reviews.json']
TS=['src/data/sources.ts','src/data/checks.ts','src/data/relationships.ts']
EXCEPTIONS={'docs/QA.md','README.md','docs/PROGRESS.md','docs/coverage.json','editorial/pending-012/NEXT.md'}
def old(name):return subprocess.check_output(['git','show',BASE+':'+name],cwd=R)
def sha(data):return hashlib.sha256(data).hexdigest()
def main():
    errors=[];objects={};exact=0;recovery=0
    inserted=json.loads((P/'figure-insertion-012c.json').read_text())['files']
    for name,item in inserted.items():
        text=(R/name).read_text()
        if text.count(item['block'])!=1 or text.replace(item['block'],'',1).encode()!=old(name):errors.append('Draft body changed beyond figure insertion: '+name)
    for name in JSON:
        before=json.loads(old(name));after=json.loads((R/name).read_text());objects[name]=len(before)
        if any(after.get(k)!=v for k,v in before.items()) or set(after)-set(before)!=set(TOPICS):errors.append('Old objects or additions differ: '+name)
    for name in TS:
        diff=difflib.SequenceMatcher(None,old(name).splitlines(True),(R/name).read_bytes().splitlines(True),autojunk=False)
        if any(tag not in ('equal','insert') for tag,*_ in diff.get_opcodes()):errors.append('Non-insertion data change: '+name)
    for item in subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=R).split(b'\0'):
        if not item:continue
        header,name=item.split(b'\t',1);name=name.decode()
        if name in EXCEPTIONS or name in JSON+TS or name in inserted:continue
        path=R/name
        if not path.is_file():errors.append('Missing baseline file: '+name);continue
        data=path.read_bytes();oid=header.decode().split()[2]
        if hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()!=oid:errors.append('Baseline bytes differ: '+name)
        exact+=1;recovery+=name.startswith('editorial/recovery-2026-09-07-desktop/payload/')
    for name in ['docs/QA.md','editorial/pending-012/NEXT.md']:
        if not (R/name).read_bytes().endswith(old(name)):errors.append('Lost history: '+name)
    stage=json.loads((P/'stage-validation-012c.json').read_text())
    for name,digest in stage['candidateFiles'].items():
        if sha((R/name).read_bytes())!=digest:errors.append('Candidate differs: '+name)
    for topic in TOPICS:
        for lang in ['en','zh']:
            draft=(P/f'drafts-012c/{topic}/{lang}.mdx').read_text().split('---\n',2)[2]
            published=(R/f'src/content/articles/{lang}/{topic}.mdx').read_text().split('---\n',2)[2]
            if draft!=published:errors.append('Authored body differs: '+topic+'/'+lang)
    coverage=json.loads((R/'docs/coverage.json').read_text())['actual'];assert coverage['bilingualTopics']==561 and coverage['articles']==1122 and coverage['paperGuides']==0
    report=dict(status='failed' if errors else 'passed',date='2026-09-20',base=BASE,exactPriorFiles=exact,recoveryPayloads=recovery,unchangedJsonObjects=objects,candidateFiles=len(stage['candidateFiles']),frozenPayloads=18,errors=errors,scope='Old blobs/objects including previous WGAN correction; insertion-only data, exact authored bodies and exact accepted candidate. Full edition remains incomplete.')
    with (P/'preservation-012c-publication.json').open('x') as out:json.dump(report,out,indent=2);out.write('\n')
    print(json.dumps({k:v for k,v in report.items() if k!='scope'}));assert not errors
if __name__=='__main__':main()
