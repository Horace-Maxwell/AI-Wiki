"""Bind the inspected 013d figure evidence and add reversible figure blocks once."""
from pathlib import Path
import difflib,hashlib,html,json,shutil,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-013'
CAPTIONS={'instruction-tuning': ('Known keywords make new templates easy; task and synonym holdouts reveal a different boundary.', '已知关键词让新模板变容易；任务与同义词留出展示另一条边界。'), 'supervised-finetuning': ('Token and example averaging reweight the same answers and move the EOS optimum.', '词元与样本平均给相同答案不同权重，改变EOS最优概率。'), 'lora': ('Actual factor training reaches the declared SVD bounds; zeroing both factors prevents learning.', '真实因子训练达到指定SVD界；两因子同时置零会阻止学习。'), 'qlora': ('Packed codes, scale overhead and trainable factors account for different costs and errors.', '打包编码、尺度开销与可训练因子对应不同成本和误差。'), 'adapters': ('A nonlinear residual adapter fits a curved target that the best affine map cannot exactly represent.', '非线性残差适配器拟合了最佳仿射映射不能精确表示的弯曲目标。'), 'prompt-tuning': ('Six input values learn through 33 fixed weights while the gradient path stays intact.', '六个输入值经过33个固定权重学习，梯度路径保持完整。')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 report=P/'figure-insertion-013d.json';assert not report.exists()
 old=json.loads((P/'checkpoint-013d-drafts.json').read_text())
 for name,h in old['files'].items():assert sha(R/name)==h,('Stale draft',name)
 source=Path('/private/tmp/aiwiki-013d-figures-reviewed');browser=json.loads((source/'report.json').read_text())
 assert browser['status']=='passed' and len(browser['results'])==36 and not browser['errors']
 dest=P/'figure-evidence-013d';shutil.copytree(source,dest)
 observations={t:dict(screenshots=[str((dest/f'{t}-{suffix}.png').relative_to(R)) for suffix in ['zh-390','en-1536']],method='Single AI author viewed all12 initial selected captures;7 changed final captures directly re-viewed and5 final captures verified byte-identical to viewed images. Checked labels, task boundaries, loss weighting, SVD/quantization costs, nonlinearity and prompt gradients; other variants checked geometrically.') for t in CAPTIONS}
 with (dest/'observations.json').open('x') as f:json.dump(observations,f,ensure_ascii=False,indent=2);f.write('\n')
 scripts=['render-finetuning-examples.py','render-training-data-examples.py','render-pretraining-examples.py','render-position-models-examples.py','render-codecs-metrics-examples.py','render-audio-foundations-examples.py','render-language-task-examples.py','render-structured-nlp-examples.py','check-figure-group.mjs','refine-finetuning-figure-labels.py']
 files=list(dest.glob('*'))+[P/'figure-visual-comparison-013d.json']+[p for p in (P/'figure-revisions-013d').rglob('*') if p.is_file()]+[R/'scripts'/n for n in scripts]+[R/'tests/test_finetuning_figures.py',R/'tests/computed_figure_checks.py',P/'figure-tests-013d-reviewed.txt',P/'settings-013d.json',R/'requirements-examples.txt']
 for t in CAPTIONS:files+=list((R/'public/examples/generative'/t).glob('*'))
 with (P/'checkpoint-013d-figures.json').open('x') as f:json.dump(dict(status='passed',numericTests=11,responsiveCases=36,actuallyViewedScreenshots=12,scope='Computed figures and isolated browser harness; no full article acceptance yet.',files={str(p.relative_to(R)):sha(p) for p in files}),f,indent=2);f.write('\n')
 records={};patch=[];changes={}
 for topic,captions in CAPTIONS.items():
  for lang,caption in zip(['en','zh'],captions):
   path=P/'drafts-013d'/topic/(lang+'.mdx');before=path.read_text();anchor='<h2 id="theory">'
   assert before.count(anchor)==1 and 'data-generative-figure' not in before
   height=ET.parse(R/f'public/examples/generative/{topic}/{lang}.svg').getroot().attrib['viewBox'].split()[3]
   block=f'<figure data-generative-figure="{topic}">\n  <picture>\n    <source media="(max-width: 600px)" srcSet="/examples/generative/{topic}/{lang}-mobile.svg" />\n    <img src="/examples/generative/{topic}/{lang}.svg" alt="{html.escape(caption,quote=True)}" width="640" height="{height}" loading="lazy" />\n  </picture>\n  <figcaption>{caption}</figcaption>\n</figure>\n\n'
   after=before.replace(anchor,block+anchor,1);assert after.replace(block,'',1)==before
   name=str(path.relative_to(R));records[name]=dict(before=sha(path),after=hashlib.sha256(after.encode()).hexdigest(),block=block)
   patch+=difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+' (before)',tofile=name);changes[path]=after
 with (P/'figure-insertion-013d.patch').open('x') as f:f.write(''.join(patch))
 for path,text in changes.items():path.write_text(text)
 with report.open('x') as f:json.dump(dict(status='passed',scope='Twelve reversible figure blocks; original manuscript bytes recover exactly.',files=records),f,ensure_ascii=False,indent=2);f.write('\n')
 print('Twelve figure blocks inserted; no publication.')
if __name__=='__main__':main()
