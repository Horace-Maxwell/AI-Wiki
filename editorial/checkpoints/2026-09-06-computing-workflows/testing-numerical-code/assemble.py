from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().strip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
output=out.getvalue().strip();(p/'example.stdout.txt').write_text(output+'\n')
for lang in ('en','zh'):
 info={'topic':'testing-numerical-code','locale':lang,'title':{'en':'Testing numerical code: evidence before tolerance','zh':'数值代码测试：先找证据，再谈容差'}[lang],'description':{'en':'Test loss and gradient contracts with exact checkpoints, independent references, finite differences and explicit numerical tolerances.','zh':'用精确检查点、独立参照、有限差分和明确容差，检验损失与梯度约定。'}[lang],'kind':'concept','level':'intermediate','sources':['numpy-allclose-1-26','numpy-assert-allclose-1-26','cs231n-learning'],'version':1,'review':'written'}
 body=(p/f'{lang}.body').read_text().replace('__CODE__','```python\n'+code+'\n```').replace('__OUTPUT__','```text\n'+output+'\n```')
 (p/f'{lang}.mdx').write_text('---\n'+json.dumps(info,ensure_ascii=False)+'\n---\n\n'+body)
