from pathlib import Path
import contextlib,io,json
p=Path(__file__).parent;code=(p/'example.py').read_text().strip();out=io.StringIO()
with contextlib.redirect_stdout(out):exec(code,{'__name__':'__main__'})
for lang,title,desc in [('en','Random seeds: state, replay and task ownership','Control private random state, checkpoints, task identities and the limits of cross-version or parallel replay.'),('zh','随机种子：状态、重放与任务归属','控制私有随机状态、检查点与任务身份，理解跨版本及并行重放的边界。')]:
 body=(p/f'{lang}.body').read_text().replace('@@CODE@@','```python\n'+code+'\n```').replace('@@OUTPUT@@','```text\n'+out.getvalue().strip()+'\n```')
 front={'topic':'random-seeds','locale':lang,'title':title,'description':desc,'kind':'engineering','level':'beginner','sources':['python-random-3-12','cpython-random-core-3-12-4','numpy-parallel-random-1-26','numpy-random-compatibility-1-26'],'version':1,'review':'written'}
 (p/f'{lang}.mdx').write_text('---\n'+json.dumps(front,ensure_ascii=False)+'\n---\n\n'+body)
