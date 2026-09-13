"""One-time insertion of validated 011f figures; preserve the prior draft bytes."""
from pathlib import Path
import difflib,hashlib,html,json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011'
CAPTIONS={'chinese-nlp': ('The same seven-character text has two invented annotation granularities. Word and boundary F1 differ, while expanding character seeds to whole words increases the expected selection budget. Positions use code points.', '同一七字文本采用两种虚构标注粒度，词与边界F1不同；字符种子扩展到整词后，期望选择预算增加。位置按代码点计。'), 'language-evaluation': ('A fixed pair of outputs reverses ranking under sentence averaging and pooled counts. Four paired resamples show signed score differences; neither a positive fraction nor high overlap establishes real-world superiority or correct meaning.', '固定输出在句平均与汇总计数下排名反转。四次配对重采样展示有符号分数差；正差比例或高重合都不能证明真实优势或含义正确。'), 'computational-pragmatics': ('With supplied literal meanings, the listener reasons about alternatives left unsaid. Increasing only the cost of saying square reverses the red-circle preference; priors and alternative sets remain explicit assumptions.', '给定字面意义，听者利用没有说出的备选作推断。只提高说方的成本，就能反转红圆片偏好；先验与备选集仍是明确假设。')}

def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    report=P/'figure-insertion-011f.json';patch=P/'figure-insertion-011f.patch'
    if report.exists() or patch.exists():raise ValueError('Insertion already recorded; do not overwrite')
    browser=json.loads((P/'figures-011f/browser-final.json').read_text());assert browser['status']=='passed' and len(browser['results'])==18 and not browser['errors']
    changes={};diff=[];records={}
    for topic,captions in CAPTIONS.items():
        for lang,caption in zip(('en','zh'),captions):
            path=P/'drafts-011f'/topic/(lang+'.mdx');before=path.read_text();assert 'data-language-finale-figure' not in before
            anchor='<h2 id="theory">';assert before.count(anchor)==1
            asset=R/f'public/examples/nlp/{topic}/{lang}.svg';height=ET.parse(asset).getroot().attrib['viewBox'].split()[3]
            escaped=html.escape(caption,quote=True)
            block=f'<figure data-language-finale-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/nlp/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/nlp/{topic}/{lang}.svg" alt="{escaped}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
            after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
            changes[path]=after;name=str(path.relative_to(R));diff.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name))
            records[name]={'before':sha(before.encode()),'after':sha(after.encode()),'block':block}
    with patch.open('x') as out:out.write(''.join(diff))
    for path,text in changes.items():path.write_text(text)
    with report.open('x') as out:json.dump({'status':'passed','scope':'Only figure blocks inserted; removing each exact block restores the entire previous draft. Publication and new validation still required.','files':records},out,ensure_ascii=False,indent=2);out.write('\n')
    print('Inserted 6 figure blocks; original draft bytes preserved in reversible patch.')
if __name__=='__main__':main()
