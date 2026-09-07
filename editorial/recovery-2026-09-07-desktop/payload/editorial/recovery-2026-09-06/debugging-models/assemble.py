from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().strip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
output=out.getvalue().strip();(p/'example.stdout.txt').write_text(output+'\n')
for lang in ('en','zh'):
 info={'topic':'debugging-models','locale':lang,'title':{'en':'Model debugging: separate data, gradients and updates','zh':'模型调试：分清数据、梯度与更新'}[lang],'description':{'en':'Use a known quadratic model to distinguish stalled updates, unsuitable rates, label misalignment and lost feature information.','zh':'用答案已知的二次模型，区分更新停滞、学习率不当、标签错位与特征信息丢失。'}[lang],'kind':'concept','level':'intermediate','sources':['cs231n-learning','google-rules-of-ml'],'version':1,'review':'written'}
 body=(p/f'{lang}.body').read_text().replace('__CODE__','```python\n'+code+'\n```').replace('__OUTPUT__','```text\n'+output+'\n```')
 (p/f'{lang}.mdx').write_text('---\n'+json.dumps(info,ensure_ascii=False)+'\n---\n\n'+body)
