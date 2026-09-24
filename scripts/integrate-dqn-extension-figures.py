"""Insert eight reviewed 015a figures while retaining manuscripts and actual capture evidence."""
from pathlib import Path
import difflib
import hashlib
import html
import json
import shutil
import xml.etree.ElementTree as ET

R = Path(__file__).resolve().parents[1]
P = R / 'editorial/pending-015'
CAPTIONS = {
    'double-dqn': ('Independent evaluation removes selected noise in the exact toy example, but can underestimate. In the separate four-state experiment both methods average 0.4645 across eight seeds.',
                   '精确玩具例中独立评价不继承选中的噪声，但可能低估；另一个四状态实验中，两方法八种子平均回报都为0.4645。'),
    'dueling-dqn': ('Mean aggregation separates a common value from centered advantages. The matrix shows fitted Q values for nine fixed supervised targets; raw common shifts still cancel.',
                    '均值聚合分出共同价值与中心化优势。矩阵显示九个固定监督目标的拟合Q值；原始优势的公共平移仍会抵消。'),
    'prioritized-replay': ('Raw beta-one weights recover the fixed-buffer uniform gradient expectation; global max normalization rescales it. Probability rows track the last repeated update and the next overwrite.',
                           '原始beta=1权重恢复固定缓存的均匀梯度期望，全局最大归一化则缩放它；概率行跟踪重复取最后更新及后续覆盖。'),
    'distributional-rl': ('Five-atom projection preserves total mass and, without clipping, the transformed mean; it need not preserve variance. A terminal reward on an exact atom keeps all its mass.',
                          '五原子投影保留总质量，未截断时也保留变换后均值，但不保证保留方差；终止奖励恰落原子时保留全部质量。'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    target = P / 'figure-insertion-015a.json'
    dest = P / 'figure-evidence-015a'
    archive = P / 'draft-revisions-015a/before-figures'
    patch = P / 'figure-insertion-015a.patch'
    assert not any(p.exists() for p in [target,dest,archive,patch])
    old = json.loads((P/'checkpoint-015a-drafts.json').read_text())
    assert old['status']=='draft-checkpoint-passed' and old['tests']==58
    for name,digest in old['files'].items(): assert sha(R/name)==digest,name
    initial = json.loads((P/'figure-inputs-015a-initial.json').read_text())
    revised = {'dueling-dqn','prioritized-replay'}
    corrections = P/'figure-revisions-015a/labels-and-range'
    for name,digest in initial.items():
        if sha(R/name)!=digest:
            parts=Path(name).parts
            saved = corrections/parts[3]/parts[4] if name.startswith('public/examples/generative/') else corrections/Path(name).name
            assert sha(saved)==digest,('Unaccounted input change',name)
    log=(P/'figure-tests-015a-reviewed.txt').read_text()
    assert 'Ran 14 tests' in log and log.rstrip().endswith('OK')
    caches={name:Path('/private/tmp/aiwiki-015a-figures-'+name) for name in ['initial','reviewed']}
    reports={name:json.loads((folder/'report.json').read_text()) for name,folder in caches.items()}
    for name,count in [('initial',24),('reviewed',12)]:
        assert reports[name]['status']=='passed' and len(reports[name]['results'])==count and not reports[name]['errors']
    observations={};current=[]
    for topic in CAPTIONS:
        version='reviewed' if topic in revised else 'initial'
        rows=[r for r in reports[version]['results'] if r['topic']==topic]
        assert len(rows)==6 and not any(r['clipped'] for r in rows)
        current.extend(dict(row,evidenceSet=version) for row in rows)
        observations[topic]=dict(reviewer='Single AI author',screenshots=[
            dict(file=version+'/'+topic+'-'+suffix+'.png',sha256=sha(caches[version]/(topic+'-'+suffix+'.png')),
                 method='Directly viewed this exact capture; no screenshot identity inferred from equal SVGs')
            for suffix in ['zh-390','en-1536']],
            observations='Read labels, displayed values, axes and scope notes in Chinese mobile and English desktop captures. No clipping or overlap observed. This isolated harness is not full article acceptance.')
    dest.mkdir()
    for version,folder in caches.items(): shutil.copytree(folder,dest/version)
    with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
    with (dest/'report.json').open('x') as f:
        json.dump(dict(status='passed',results=current,errors=[],currentResponsiveCases=24,currentSelectedCapturesViewed=8,
                       scope='Two unchanged groups use their directly viewed initial captures; two changed groups use directly viewed revised captures. Browser plugin not available; installed Chrome via Playwright.'),f,ensure_ascii=False,indent=2);f.write('\n')
    changes={};records={};diff=[]
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(['en','zh'],captions):
            path=P/'drafts-015a'/topic/(lang+'.mdx')
            before=path.read_text();anchor='<h2 id="theory">'
            assert before.count(anchor)==1 and 'data-generative-figure' not in before
            height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1)
            assert after.replace(block,'',1)==before
            backup=archive/topic/path.name;backup.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,backup)
            name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block,backup=str(backup.relative_to(R)))
            changes[path]=after
            diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
    with patch.open('x') as f:f.write(''.join(diff))
    for path,value in changes.items():path.write_text(value)
    with target.open('x') as f:
        json.dump(dict(status='passed',numericTests=14,responsiveCases=24,directlyViewedCurrentCaptures=8,
                       scope='Eight reversible figure insertions only. Initial source text, formulas, code and references preserved; no publication.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
    with (P/'figure-inputs-015a-integrated.json').open('x') as f:
        json.dump({name:sha(R/name) for name in initial},f,indent=2);f.write('\n')
    print('Eight reviewed figure blocks inserted;24 current responsive cases and8 directly viewed selected captures retained.')


if __name__=='__main__':
    main()
