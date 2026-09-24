"""One-shot, reversible 015b editorial correction with protected-block checks."""
from pathlib import Path
import hashlib
import json
import re
import shutil

R=Path(__file__).resolve().parents[1]
P=R/'editorial/pending-015'
BACK=P/'draft-revisions-015b/initial'
META_KEYS=('aliases','prerequisites','related','objectives','sources','quiz')


def digest(data): return hashlib.sha256(data).hexdigest()


def protected(text):
    return re.findall(r'\$\$.*?\$\$|```.*?```|<h2 id="[^"]+">|^\[[^\]]+\]: .+$',text,re.S|re.M)


def main():
    assert not BACK.exists()
    settings=json.loads((P/'settings-015b.json').read_text())
    changes=[]
    # Explicit lexical contexts only: no generic letter/digit rewrite of MDX.
    words=('Adding All action Action advantage and approximately approaches around about baseline below between '
           'by code colleagues commit confirms corresponding costs damping dated discount documentation earns '
           'epsilon fractions from for gives ICML ICLR is KL Learning length limit lines May most of on or '
           'PDF plus PMLR preset probability rate ratio ratios remains returns reward runs samples seeds '
           'then the threshold times toward to Tsitsiklis uses value weight with yields appeared posted').split()
    pattern=re.compile(r'\b('+'|'.join(words)+r')(?=\d)')
    for topic,spec in settings.items():
        for path in (P/'manuscript-inputs-015b'/f'{topic}.en.md',P/'drafts-015b'/topic/'en.mdx'):
            before=path.read_text()
            # Only plain prose lines. Math, code, metadata, tags and reference definitions are untouched.
            math_block=code_block=front=False
            result=[]
            for index,line in enumerate(before.splitlines(keepends=True)):
                if index==0 and line.strip()=='---': front=True;result.append(line);continue
                if front:
                    result.append(line)
                    if line.strip()=='---':front=False
                    continue
                if line.startswith('```'):code_block=not code_block;result.append(line);continue
                if line.strip()=='$$':math_block=not math_block;result.append(line);continue
                if code_block or math_block or line.startswith(('<','[','{{')):
                    result.append(line);continue
                # Split out URLs, inline code and markdown destinations before lexical edits.
                parts=re.split(r'(`[^`]*`|https?://\S+|\]\([^)]*\))',line)
                for i in range(0,len(parts),2):
                    parts[i]=pattern.sub(r'\1 ',parts[i]).replace("Williams's1992", "Williams's 1992").replace('Eq7','Eq. 7').replace('Eqs10/11','Eqs. 10/11').replace('lengthT','length T').replace('length100','length 100').replace('with100','with 100')
                result.append(''.join(parts))
            after=''.join(result)
            assert protected(before)==protected(after),(path,'protected content changed')
            old=path.read_bytes(); dest=BACK/path.relative_to(P);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
            path.write_text(after)
            changes.append({'path':str(path.relative_to(R)),'before':digest(old),'after':digest(path.read_bytes()),'reason':'Explicit English lexical spacing; formulas, code, anchors and reference definitions unchanged.'})
        path=P/'drafts-015b'/topic/'metadata.json'
        old=path.read_bytes();dest=BACK/path.relative_to(P);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
        assert json.loads(old)==spec
        path.write_text(json.dumps({topic:{k:spec[k] for k in META_KEYS}},ensure_ascii=False,indent=2)+'\n')
        changes.append({'path':str(path.relative_to(R)),'before':digest(old),'after':digest(path.read_bytes()),'reason':'Fix metadata envelope to existing publisher/alias contract; topic field values unchanged.'})
    (BACK/'changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n')
    print('Six metadata envelopes corrected; English prose spacing edited with protected-block identity checks.')


if __name__=='__main__':main()
