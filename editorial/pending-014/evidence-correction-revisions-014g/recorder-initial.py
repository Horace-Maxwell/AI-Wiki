"""Supplement misarchived 014g figure captures without altering historical evidence."""
from pathlib import Path
import hashlib,json,shutil
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    dest=P/'figure-evidence-014g-corrected';assert not dest.exists()
    cache=Path('/private/tmp/aiwiki-014g-figures-reviewed');initial=P/'figure-evidence-014g-initial'
    report=json.loads((cache/'report.json').read_text());assert report['status']=='passed' and len(report['results'])==36 and not report['errors']
    observed={('reinforcement-learning','zh-390'),('reinforcement-learning','en-1536'),('value-iteration','zh-390')};rows=[]
    settings=json.loads((P/'settings-014g.json').read_text());reviews=json.loads((R/'src/data/reviews.json').read_text())
    for topic in settings:
        for name,h in reviews[topic]['dependencies'].items():assert sha(R/name)==h,name
        for lang,h in reviews[topic]['files'].items():assert sha(R/f'src/content/articles/{lang}/{topic}.mdx')==h
        for suffix in ['zh-390','en-1536']:
            name=topic+'-'+suffix+'.png';same=sha(cache/name)==sha(initial/name)
            assert same or (topic,suffix) in observed
            rows.append(dict(file=name,sha256=sha(cache/name),sameAsInitial=same,method='Re-viewed in this correction' if (topic,suffix) in observed else 'Byte-identical to the originally viewed initial capture'))
    assert sum(x['sameAsInitial'] for x in rows)==9
    log=Path('/private/tmp/aiwiki-014g-evidence-correction-tests.txt');assert 'Ran 12 tests' in log.read_text() and log.read_text().rstrip().endswith('OK')
    shutil.copytree(cache,dest);shutil.copy2(log,dest/'production-figure-tests.txt')
    record=dict(status='corrected',date='2026-09-23',reviewer='Single AI author',reason='014g insertion script accidentally selected the initial capture directory and compared unchanged captures with themselves. Historical observations mislabeled those initial images as final. Actual reviewed captures existed; final article captures and production assets were already correct.',scope='Corrects the evidence package only. No article, asset, review hash, frozen payload or historical report modified.',responsiveCases=36,productionFigureTests=12,selectedScreenshots=rows,files={str(p.relative_to(R)):sha(p) for p in dest.iterdir()})
    with (P/'figure-evidence-correction-014g.json').open('x') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
    with (R/'docs/research/014g-figure-evidence-correction.md').open('x') as f:f.write('''# 014g独立图截图归档纠正

2026-09-23，014h接续时发现：旧integrate-rl-foundations-figures.py将cache误指向initial，未变图的比较也成了同路径自比。因而figure-evidence-014g及其observations错误归档/标注初版截图。原记录保留，不刷新旧SHA，不重跑旧出版器。

真正的reviewed缓存仍在，原36组合检查通过；本次补存到[正确截图包](../../editorial/pending-014/figure-evidence-014g-corrected/report.json)。12选定图中9张与原先实际查看的初版图字节相同；其余3张（强化学习两语、价值迭代中文手机）本次重新实看，标点分行已修。全部24截图按原缓存补存，查看范围仍只声明选定12张。

本次另运行12生产图检查，通过实际MDX取数/渲染一致性和数值几何检查；逐项核生产正文与SVG仍符合原reviews SHA。原18张最终文章截图当时使用的是修订后图，未受错误复制影响。没有改内容、图、冻结稿或其审校SHA，仅更正独立图证据包。依据见[纠正记录](../../editorial/pending-014/figure-evidence-correction-014g.json)。

新014h插图流程直接指定本批已核缓存，并校验独立输入指纹；不要复制旧脚本中有问题的cache赋值。此纠正不扩大原审校范围或宣称独立人工审查。
''')
    print('Corrected 014g capture package:9 identical selected images,3 re-viewed; production unchanged.')
if __name__=='__main__':main()
