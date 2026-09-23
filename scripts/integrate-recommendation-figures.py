"""Bind the inspected 014c figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-014'
CAPTIONS={'recommendation-systems': ('Candidate inclusion limits what ranking can recover; future events inflate historical counts.', '候选范围限制排序能找回的内容；未来事件会虚增历史次数。'), 'collaborative-filtering': ('The same four co-raters produce raw similarities and support-shrunk positive weights.', '同样四位共同评分者产生原始相似度与按支持数收缩的正权重。'), 'matrix-factorization-recsys': ('Three models use the same synthetic holdout; a falling training objective is a separate quantity.', '三个模型使用同一合成留出集；下降的训练目标是另一个量。'), 'implicit-feedback': ('Positive counts share a binary target while confidence weights differ; the one-dimensional solve is separate.', '正次数共享二值目标，置信权重不同；一维求解另设固定条件。'), 'content-based-recommendation': ('Identical item attributes tie, and negative model scores expose the probability interpretation error.', '相同物品属性产生并列，负分数说明不能把分数解释成概率。'), 'factorization-machines': ('A trained two-way FM fits synthetic interactions; the held-out comparison is not a public benchmark.', '训练二阶FM拟合合成交互；留出比较不是公共基准成绩。')}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-014c.json';assert not report.exists()
 old=json.loads((P/'checkpoint-014c-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-014c-figures-reviewed');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
 dest=P/'figure-evidence-014c';shutil.copytree(source,dest)
 shutil.copytree(Path('/private/tmp/aiwiki-014c-figures'),P/'figure-revisions-014c/initial-browser')
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author viewed all12 initial selected captures, then viewed both updated matrix-factorization captures. The other11 selected current images are byte-identical to images already viewed. Checked candidate ceilings, support shrinkage, held-out/training distinction, preference/confidence, signed profile scores and FM limits; all36 cases passed geometry checks. Browser plugin not available; installed Chrome via repository Playwright.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-recommendation-examples.py','render-vector-index-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs']
 files=list(dest.glob('*'))+[p for p in (P/'figure-revisions-014c').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_recommendation_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-014c-reviewed.txt',P/'settings-014c.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-014c-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=11,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-014c'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-014c.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Twelve reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Twelve figure blocks inserted; no publication.')
if __name__=='__main__':main()
