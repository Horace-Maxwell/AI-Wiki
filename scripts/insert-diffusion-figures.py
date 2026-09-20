"""One-time insertion of validated 012d figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-012'
CAPTIONS={
 'ddpm': ('Conditional variance, sampling spread and noise-regression error separate the sources of approximation.', '条件方差、采样分散程度与噪声回归误差，区分近似来源。'),
 'ddim': ('Step count, conditional uncertainty and seeded sampling explain why deterministic does not mean exact.', '步数、条件不确定性与固定种子采样，解释确定性为什么不等于精确。'),
 'score-matching': ('Fitted score fields and a bounded-support counterexample show why the target density and boundary conditions matter.', '拟合score场与有界支持反例，说明目标密度和边界条件的作用。'),
 'score-sde': ('Solver errors and a wrong-drift counterexample distinguish the reverse SDE from its probability flow.', '求解误差与错误漂移反例，区分反向SDE及其概率流。')}


def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-012d.json';patch=P/'figure-insertion-012d.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figure-evidence-012d/report.json').read_text());assert browser['status']=='passed' and len(browser['results'])==24 and not browser['errors']
    evidence=json.loads((P/'checkpoint-012d-figures-reviewed.json').read_text());assert evidence['status']=='passed'
    for name,digest in evidence['files'].items():assert sha((R/name).read_bytes())==digest,('Stale figure input',name)
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-012d'/topic/(lang+'.mdx');before=path.read_text();assert 'data-generative-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/generative/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 8 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
