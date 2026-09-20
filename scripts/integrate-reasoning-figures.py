"""Bind the inspected 013f figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
CAPTIONS={'chain-of-thought': ('An authored probability table separates a correct answer from valid intermediate steps.', '原创概率表把答案正确与中间步骤有效分开。'), 'self-consistency': ('Exact voting probabilities show how shared errors can limit repeated sampling.', '精确投票概率展示共享错误如何限制重复采样。'), 'tree-of-thoughts': ('Exact arithmetic search can lose a valid solution when its beam is too narrow.', '精确算术搜索也会因束过窄而丢失有效解。'), 'test-time-compute': ('An oracle allocation makes the assumptions and the cost of probing visible.', '参照分配明确标出已知概率假设和探测成本。'), 'process-supervision': ('Oracle arithmetic features distinguish step labels from final-answer labels.', '算术真值特征分开步骤标签与最终答案标签。'), 'verifiable-rewards': ('Checking card usage changes which shortcuts receive rewards.', '是否检查用牌条件，会改变捷径能否拿到奖励。')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-013f.json';assert not report.exists()
 old=json.loads((P/'checkpoint-013f-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-013f-figures-reviewed');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
 dest=P/'figure-evidence-013f';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author directly viewed all12 selected final captures. Checked path masses, correlated voting, exact arithmetic search, budget accounting, step versus outcome labels and verifier scope; all36 variants checked geometrically.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-reasoning-examples.py','render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs','refine-reasoning-figure-labels.py']
 files=list(dest.glob('*'))+[p for p in (P/'figure-revisions-013f').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_reasoning_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-013f-reviewed.txt',P/'settings-013f.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-013f-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=11,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-013f'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-013f.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Twelve reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Twelve figure blocks inserted; no publication.')
if __name__=='__main__':main()
