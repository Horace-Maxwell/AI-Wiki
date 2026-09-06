from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().strip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
for lang,title,desc in [('en','Vectorization: move the loop, control the memory','Compute nearest-reference assignments in reusable NumPy blocks, account for buffers and test numerical rewrites.'),('zh','向量化：移动循环，控制内存','用可复用 NumPy 分块计算最近参考，核算缓冲区并检验数值改写。')]:
 body=(p/f'{lang}.body').read_text().replace('@@CODE@@','```python\n'+code+'\n```').replace('@@OUTPUT@@','```text\n'+out.getvalue().strip()+'\n```')
 front={'topic':'vectorization','locale':lang,'title':title,'description':desc,'kind':'engineering','level':'intermediate','sources':['numpy-broadcasting-1-26','numpy-einsum-1-26','numpy-argmin-1-26','numpy-vectorize-1-26'],'version':1,'review':'written'}
 (p/f'{lang}.mdx').write_text('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
