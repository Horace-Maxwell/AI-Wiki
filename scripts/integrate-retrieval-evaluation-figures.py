"""Insert four reversible 014f figure blocks after numerical and visual review."""
from pathlib import Path
import difflib
import hashlib
import html
import json
import shutil
import xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={
    'retrieval-metrics': ('A fixed judgment table gives different answers for different objectives; gain conventions and query weights are explicit.', '固定判断表在不同目标下得到不同分数；图中明确增益约定与查询权重。'),
    'search-relevance-judgments': ('Unjudged and negative documents remain distinct. Pool expansion changes labels; condensing changes which positions are scored.', '未标注与不相关分别保留。扩充池改变已知标签，压缩排序改变参与计分的位置。'),
}


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    report=P/'figure-insertion-014f.json';patch=P/'figure-insertion-014f.patch';dest=P/'figure-evidence-014f'
    assert not any(p.exists() for p in [report,patch,dest])
    previous=json.loads((P/'draft-validation-014f-navigation.json').read_text())
    assert previous['status']=='passed' and previous['tests']==27
    for name,value in previous['files'].items():assert sha(R/name)==value, name
    numeric=(P/'figure-tests-014f-accepted.txt').read_text()
    assert 'Ran 9 tests' in numeric and numeric.rstrip().endswith('OK')
    cache=Path('/private/tmp/aiwiki-014f-figures-accepted');browser=json.loads((cache/'report.json').read_text())
    assert browser['status']=='passed' and len(browser['results'])==12 and not browser['errors']
    observations={}
    for topic in CAPTIONS:
        rows=[]
        for suffix in ['zh-390','en-1536']:
            name=f'{topic}-{suffix}.png'
            if topic=='retrieval-metrics':
                assert (cache/name).read_bytes()==(Path('/private/tmp/aiwiki-014f-figures-reviewed')/name).read_bytes()
            rows.append(dict(file=name,sha256=sha(cache/name),method='Directly viewed final capture' if topic=='search-relevance-judgments' else 'Byte-identical to directly viewed earlier capture'))
        observations[topic]=dict(screenshots=rows,reviewer='Single AI author',observations='Checked the displayed values, labels, scales, missing versus zero, actual scored IDs and mobile/desktop text. Separate figure harness, not the full article.')
    changes={};records={};diff=[]
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(['en','zh'],captions):
            path=P/'drafts-014f'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
            assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
            changes[path]=after;diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
    shutil.copytree(cache,dest)
    with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
    with patch.open('x') as f:f.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as f:json.dump(dict(status='passed',numericTests=9,responsiveCases=12,actuallyViewedCurrentScreenshots=4,scope='Four reversible insertions; no other manuscript changes or publication.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
    print('Four reviewed figure blocks inserted; publication still pending.')


if __name__=='__main__':main()
